
from unittest.mock import patch

import pytest

from cache import LRUCache
from models import Book, Copy
from database import initialize_database
from sqlite_store import (
    SqliteBookRepository,
    SqliteLoanRepository
)
from library_service import LibraryService


# Temporary SQLite database fixture
@pytest.fixture
def library(tmp_path):

    db_path = str(tmp_path / "test_cache.db")

    initialize_database(db_path)

    book_repo = SqliteBookRepository(db_path)
    loan_repo = SqliteLoanRepository(db_path)

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="ISBN001"
    )

    book_repo.add(book)

    book_repo.add_copy(
        Copy(
            copy_id="COPY001",
            book=book
        )
    )

    return LibraryService(book_repo, loan_repo)


# Test 1: Cache hit
def test_cache_hit():

    cache = LRUCache(max_size=3)

    cache.put("python", ["Python Programming"])

    assert cache.get("python") == [
        "Python Programming"
    ]

    assert cache.stats()["hits"] == 1


# Test 2: Cache miss
def test_cache_miss():

    cache = LRUCache(max_size=3)

    assert cache.get("java") is None

    assert cache.stats()["misses"] == 1


# Test 3: LRU eviction
def test_lru_eviction():

    cache = LRUCache(max_size=2)

    cache.put("python", 1)
    cache.put("java", 2)

    cache.get("python")

    cache.put("sql", 3)

    assert cache.get("java") is None
    assert cache.get("python") == 1
    assert cache.get("sql") == 3

    assert cache.stats()["size"] == 2


# Test 4: Repeated search avoids database query
def test_search_cache_avoids_database_query(library):

    with patch.object(
        library.book_repository,
        "list",
        wraps=library.book_repository.list
    ) as database_call:

        first_result = library.search_books("Python")

        second_result = library.search_books("Python")

        assert first_result == second_result
        assert len(first_result) == 1

        assert database_call.call_count == 1

        assert library.search_cache.stats()["hits"] == 1
        assert library.search_cache.stats()["misses"] == 1


# Test 5: Checkout invalidates cache
def test_checkout_invalidates_cache(library):

    library.search_books("Python")

    assert library.search_cache.stats()["size"] == 1

    library.checkout("ISBN001", "Student")

    assert library.search_cache.stats()["size"] == 0


# Test 6: Return invalidates cache
def test_return_invalidates_cache(library):

    loan = library.checkout("ISBN001", "Student")

    library.search_books("Python")

    assert library.search_cache.stats()["size"] == 1

    library.return_copy(loan.loan_id)

    assert library.search_cache.stats()["size"] == 0


# Test 7: Case insensitive cache
def test_case_insensitive_cache(library):

    with patch.object(
        library.book_repository,
        "list",
        wraps=library.book_repository.list
    ) as database_call:

        first = library.search_books("PYTHON")

        second = library.search_books("python")

        assert first == second

        assert database_call.call_count == 1


# Test 8: Empty search results are cached
def test_empty_results_cached(library):

    with patch.object(
        library.book_repository,
        "list",
        wraps=library.book_repository.list
    ) as database_call:

        assert library.search_books("unknown") == []

        assert library.search_books("unknown") == []

        assert database_call.call_count == 1
