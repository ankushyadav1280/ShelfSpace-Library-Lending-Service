
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from models import Book, Copy
from database import initialize_database

from sqlite_store import (
    SqliteBookRepository,
    SqliteLoanRepository
)

from library_service import (
    LibraryService,
    NoCopyAvailableError
)


def test_concurrent_checkout(tmp_path):

    # Create temporary SQLite database
    db_path = str(tmp_path / "concurrency.db")

    initialize_database(db_path)

    book_repo = SqliteBookRepository(db_path)
    loan_repo = SqliteLoanRepository(db_path)

    library = LibraryService(book_repo, loan_repo)

    # Add one book with exactly one copy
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

    # Synchronize both checkout attempts
    barrier = Barrier(2)

    def attempt_checkout(borrower):

        barrier.wait(timeout=10)

        try:
            library.checkout(
                "ISBN001",
                borrower
            )

            return "success"

        except NoCopyAvailableError:

            return "conflict"

    # Execute two simultaneous requests
    with ThreadPoolExecutor(max_workers=2) as executor:

        results = list(
            executor.map(
                attempt_checkout,
                ["Student 1", "Student 2"]
            )
        )

    # Only one checkout should succeed
    assert results.count("success") == 1

    assert results.count("conflict") == 1

    # Verify actual SQLite records
    loans = loan_repo.list()

    assert len(loans) == 1

    assert loans[0].returned is False

    copy = book_repo.get_copy("COPY001")

    assert copy.is_available is False

    print("\nConcurrency test results:", results)
    print("Successful checkouts: 1")
    print("Rejected checkouts: 1")
    print("Double-checkout prevented!")
