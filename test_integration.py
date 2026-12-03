
import pytest

from models import Book, Copy
from database import initialize_database

from sqlite_store import (
    SqliteBookRepository,
    SqliteLoanRepository
)

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)


# Temporary SQLite database fixture
@pytest.fixture
def setup_library(tmp_path):

    db_path = str(tmp_path / "integration.db")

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

    library = LibraryService(
        book_repo,
        loan_repo
    )

    return library, book_repo, loan_repo, db_path


# Test 1: Successful checkout
def test_sqlite_checkout(setup_library):

    library, book_repo, loan_repo, _ = setup_library

    loan = library.checkout(
        "ISBN001",
        "Student 1"
    )

    assert loan.loan_id is not None
    assert loan.returned is False

    assert book_repo.get_copy(
        "COPY001"
    ).is_available is False

    assert loan_repo.get(loan.loan_id) is not None


# Test 2: Sold-out condition
def test_sold_out(setup_library):

    library, book_repo, loan_repo, _ = setup_library

    library.checkout("ISBN001", "Student 1")

    with pytest.raises(NoCopyAvailableError):

        library.checkout(
            "ISBN001",
            "Student 2"
        )

    assert len(loan_repo.list()) == 1

    assert book_repo.get_copy(
        "COPY001"
    ).is_available is False


# Test 3: Successful return
def test_sqlite_return(setup_library):

    library, book_repo, loan_repo, _ = setup_library

    loan = library.checkout(
        "ISBN001",
        "Student 1"
    )

    returned_loan = library.return_copy(
        loan.loan_id
    )

    assert returned_loan.returned is True

    assert book_repo.get_copy(
        "COPY001"
    ).is_available is True

    assert loan_repo.get(
        loan.loan_id
    ).returned is True


# Test 4: Checkout after return
def test_sqlite_checkout_after_return(setup_library):

    library, _, loan_repo, _ = setup_library

    first_loan = library.checkout(
        "ISBN001",
        "Student 1"
    )

    library.return_copy(first_loan.loan_id)

    second_loan = library.checkout(
        "ISBN001",
        "Student 2"
    )

    assert first_loan.loan_id != second_loan.loan_id

    assert second_loan.borrower_name == "Student 2"

    assert len(loan_repo.list()) == 2


# Test 5: Database persistence
def test_sqlite_persistence(setup_library):

    library, _, _, db_path = setup_library

    loan = library.checkout(
        "ISBN001",
        "Student 1"
    )

    # Reinitialize database and repositories
    initialize_database(db_path)

    new_book_repo = SqliteBookRepository(db_path)
    new_loan_repo = SqliteLoanRepository(db_path)

    saved_loan = new_loan_repo.get(loan.loan_id)

    assert saved_loan is not None

    assert saved_loan.borrower_name == "Student 1"

    assert saved_loan.returned is False

    assert new_book_repo.get_copy(
        "COPY001"
    ).is_available is False


# Test 6: Double return prevention
def test_sqlite_double_return(setup_library):

    library, _, _, _ = setup_library

    loan = library.checkout(
        "ISBN001",
        "Student 1"
    )

    library.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):

        library.return_copy(loan.loan_id)


# Test 7: Invalid loan ID
def test_sqlite_invalid_loan(setup_library):

    library, _, _, _ = setup_library

    with pytest.raises(LoanNotFoundError):

        library.return_copy("INVALID-ID")
