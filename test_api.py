
import pytest
from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


# Test 1: Successful checkout
def test_api_checkout_success():

    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Student"
        }
    )

    assert response.status_code == 200

    data = response.json()

    try:
        assert data["borrower_name"] == "Student"
        assert data["returned"] is False
        assert data["copy"]["is_available"] is False
    finally:
        client.post(f"/return/{data['loan_id']}")


# Test 2: No available copies
def test_api_checkout_conflict():

    first = client.post(
        "/checkout",
        json={
            "isbn": "ISBN002",
            "borrower_name": "Student 1"
        }
    )

    assert first.status_code == 200

    loan_id = first.json()["loan_id"]

    try:
        second = client.post(
            "/checkout",
            json={
                "isbn": "ISBN002",
                "borrower_name": "Student 2"
            }
        )

        assert second.status_code == 409
        assert "detail" in second.json()
    finally:
        client.post(f"/return/{loan_id}")


# Test 3: Unknown loan
def test_api_loan_not_found():

    response = client.get("/loans/INVALID999")

    assert response.status_code == 404
    assert "detail" in response.json()


# Test 4: Ranked search
def test_api_search_ranking():

    response = client.get(
        "/books/search",
        params={"q": "Python"}
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) == 7
    assert results[0]["title"] == "Python"
    assert results[0]["score"] == 10

    scores = [book["score"] for book in results]

    assert scores == sorted(scores, reverse=True)


# Test 5: Book listing
def test_api_book_listing():

    response = client.get("/books")

    assert response.status_code == 200
    assert len(response.json()) == 20


# Test 6: Successful return
def test_api_return_success():

    checkout = client.post(
        "/checkout",
        json={
            "isbn": "ISBN003",
            "borrower_name": "Student"
        }
    )

    assert checkout.status_code == 200

    loan_id = checkout.json()["loan_id"]

    response = client.post(f"/return/{loan_id}")

    assert response.status_code == 200
    assert response.json()["returned"] is True
    assert response.json()["copy"]["is_available"] is True


# Test 7: Case-insensitive search
def test_api_case_insensitive_search():

    first = client.get(
        "/books/search",
        params={"q": "Python"}
    )

    second = client.get(
        "/books/search",
        params={"q": "PYTHON"}
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


# Test 8: No search results
def test_api_no_search_results():

    response = client.get(
        "/books/search",
        params={"q": "XYZUNKNOWN"}
    )

    assert response.status_code == 200
    assert response.json() == []
