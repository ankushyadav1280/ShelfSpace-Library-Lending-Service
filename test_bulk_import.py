
import time
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

import main

from store import BookRepository, LoanRepository
from library_service import LibraryService


# Isolated test environment
@pytest.fixture
def client(monkeypatch):

    book_repo = BookRepository()
    loan_repo = LoanRepository()

    library = LibraryService(
        book_repo,
        loan_repo
    )

    monkeypatch.setattr(main, "book_repo", book_repo)
    monkeypatch.setattr(main, "loan_repo", loan_repo)
    monkeypatch.setattr(main, "library", library)

    with TestClient(main.app) as test_client:
        yield test_client


# Generate sample books
def generate_books(count):

    return [
        {
            "title": f"Book {i}",
            "author": f"Author {i}",
            "isbn": f"BULK{i:05d}"
        }
        for i in range(count)
    ]


# Test 1: Import 600 books including duplicates
def test_bulk_import_600_books(client):

    unique_books = generate_books(500)

    duplicate_books = unique_books[:100]

    payload = unique_books + duplicate_books

    start_time = time.perf_counter()

    response = client.post(
        "/books/import",
        json=payload
    )

    duration = time.perf_counter() - start_time

    assert response.status_code == 200

    result = response.json()

    assert result["total_received"] == 600
    assert result["added"] == 500
    assert result["skipped"] == 100

    assert len(main.book_repo.list()) == 500

    # Performance check
    assert duration < 5

    print("\nBulk Import Performance")
    print("Total received: 600")
    print("Successfully added: 500")
    print("Duplicates skipped: 100")
    print(f"Execution time: {duration:.4f} seconds")


# Test 2: Repeated bulk import
def test_repeated_bulk_import(client):

    payload = generate_books(500)

    first = client.post(
        "/books/import",
        json=payload
    )

    second = client.post(
        "/books/import",
        json=payload
    )

    assert first.status_code == 200
    assert second.status_code == 200

    assert first.json()["added"] == 500

    assert second.json()["added"] == 0
    assert second.json()["skipped"] == 500

    assert len(main.book_repo.list()) == 500


# Test 3: Empty import
def test_empty_bulk_import(client):

    response = client.post(
        "/books/import",
        json=[]
    )

    assert response.status_code == 200

    assert response.json()["added"] == 0
    assert response.json()["skipped"] == 0


# Test 4: Invalid request
def test_invalid_bulk_import(client):

    response = client.post(
        "/books/import",
        json=[
            {
                "title": "Invalid Book"
            }
        ]
    )

    assert response.status_code == 422


# Test 5: Imported book is searchable
def test_imported_book_search(client):

    payload = [
        {
            "title": "Advanced System Design",
            "author": "Test Author",
            "isbn": "IMPORT001"
        }
    ]

    # Cache an empty search result
    before = client.get(
        "/books/search",
        params={"q": "System Design"}
    )

    assert before.json() == []

    response = client.post(
        "/books/import",
        json=payload
    )

    assert response.status_code == 200

    # Import must invalidate the old cache
    after = client.get(
        "/books/search",
        params={"q": "System Design"}
    )

    assert after.status_code == 200
    assert len(after.json()) == 1
    assert after.json()[0]["isbn"] == "IMPORT001"


# Test 6: Imported book can be checked out
def test_imported_book_checkout(client):

    client.post(
        "/books/import",
        json=generate_books(1)
    )

    response = client.post(
        "/checkout",
        json={
            "isbn": "BULK00000",
            "borrower_name": "Student"
        }
    )

    assert response.status_code == 200

    assert response.json()["borrower_name"] == "Student"


# Test 7: Efficient duplicate checking
def test_set_based_deduplication(client):

    payload = generate_books(500)

    payload += payload[:100]

    with patch.object(
        main.book_repo,
        "list",
        wraps=main.book_repo.list
    ) as catalog_read:

        with patch.object(
            main.book_repo,
            "get",
            wraps=main.book_repo.get
        ) as individual_lookup:

            response = client.post(
                "/books/import",
                json=payload
            )

            assert response.status_code == 200

            assert catalog_read.call_count == 1

            assert individual_lookup.call_count == 0

            assert response.json()["added"] == 500
            assert response.json()["skipped"] == 100
