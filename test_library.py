
import pytest
from datetime import date, timedelta

from models import Book, Copy
from store import BookRepository, LoanRepository

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)


@pytest.fixture
def library():
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="ISBN001"
    )

    copy = Copy(
        copy_id="COPY001",
        book=book
    )

    book_repo.add(book)
    book_repo.add_copy(copy)

    return LibraryService(book_repo, loan_repo)


# Test 1: Successful checkout
def test_successful_checkout(library):
    loan = library.checkout("ISBN001", "Student")

    assert loan.borrower_name == "Student"
    assert loan.copy.is_available is False
    assert loan.returned is False
    assert loan.due_date == date.today() + timedelta(days=14)


# Test 2: No available copies
def test_no_available_copies(library):
    library.checkout("ISBN001", "Student 1")

    with pytest.raises(NoCopyAvailableError):
        library.checkout("ISBN001", "Student 2")


# Test 3: Successful return
def test_successful_return(library):
    loan = library.checkout("ISBN001", "Student")

    returned_loan = library.return_copy(loan.loan_id)

    assert returned_loan.returned is True
    assert returned_loan.copy.is_available is True


# Test 4: Already returned loan
def test_already_returned_loan(library):
    loan = library.checkout("ISBN001", "Student")

    library.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):
        library.return_copy(loan.loan_id)


# Test 5: Invalid loan ID
def test_invalid_loan_id(library):
    with pytest.raises(LoanNotFoundError):
        library.return_copy("INVALID001")


# Test 6: Checkout after return
def test_checkout_after_return(library):
    loan = library.checkout("ISBN001", "Student 1")

    library.return_copy(loan.loan_id)

    new_loan = library.checkout("ISBN001", "Student 2")

    assert new_loan.borrower_name == "Student 2"
    assert new_loan.copy.is_available is False
    assert new_loan.loan_id != loan.loan_id
