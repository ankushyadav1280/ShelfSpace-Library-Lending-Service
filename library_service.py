
from datetime import date, timedelta
from uuid import uuid4

from models import Loan
from store import BookRepository, LoanRepository


class NoCopyAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LoanAlreadyReturnedError(Exception):
    pass


class LibraryService:

    def __init__(self, book_repository: BookRepository,
                 loan_repository: LoanRepository):

        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn: str, borrower_name: str):

        copies = self.book_repository.list_copies(isbn)

        available_copy = next(
            (copy for copy in copies if copy.is_available),
            None
        )

        if available_copy is None:
            raise NoCopyAvailableError(
                f"No available copy for ISBN: {isbn}"
            )

        available_copy.is_available = False
        self.book_repository.update_copy(available_copy)

        loan = Loan(
            loan_id=str(uuid4()),
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14),
            returned=False
        )

        self.loan_repository.add(loan)

        return loan


    def return_copy(self, loan_id: str):

        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError(
                f"Loan not found: {loan_id}"
            )

        if loan.returned:
            raise LoanAlreadyReturnedError(
                f"Loan already returned: {loan_id}"
            )

        loan.returned = True
        loan.copy.is_available = True

        self.book_repository.update_copy(loan.copy)
        self.loan_repository.update(loan)

        return loan

    def search_books(self, query: str):

        query = query.strip().lower()

        if not query:
            return []

        results = []

        for book in self.book_repository.list():

            score = 0

            title = book.title.lower()
            author = book.author.lower()

            if title == query:
                score += 10

            elif query in title:
                score += 5

            if query in author:
                score += 3

            if score > 0:
                results.append({
                    "title": book.title,
                    "author": book.author,
                    "isbn": book.isbn,
                    "score": score
                })

                results = sorted(
            results,
            key=lambda item: item["score"],
            reverse=True
        )

        return results[:10]
