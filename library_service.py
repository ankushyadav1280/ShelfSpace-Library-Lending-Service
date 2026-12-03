
from datetime import date, timedelta
from uuid import uuid4
from threading import RLock

from models import Loan
from store import BookRepository, LoanRepository
from cache import LRUCache


# Shared lock for concurrent operations
operation_lock = RLock()


# Custom exceptions
class NoCopyAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LoanAlreadyReturnedError(Exception):
    pass


class LibraryService:

    def __init__(
        self,
        book_repository,
        loan_repository
    ):
        self.book_repository = book_repository
        self.loan_repository = loan_repository

        self.search_cache = LRUCache(max_size=100)

    # Thread-safe checkout
    def checkout(self, isbn, borrower_name):

        with operation_lock:

            copies = self.book_repository.list_copies(isbn)

            available_copy = next(
                (
                    copy for copy in copies
                    if copy.is_available
                ),
                None
            )

            if available_copy is None:
                raise NoCopyAvailableError(
                    f"No available copy for ISBN: {isbn}"
                )

            available_copy.is_available = False

            self.book_repository.update_copy(
                available_copy
            )

            loan = Loan(
                loan_id=str(uuid4()),
                copy=available_copy,
                borrower_name=borrower_name,
                due_date=date.today() + timedelta(days=14)
            )

            self.loan_repository.add(loan)

            self.search_cache.clear()

            return loan

    # Thread-safe return
    def return_copy(self, loan_id):

        with operation_lock:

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

            self.search_cache.clear()

            return loan

    # Ranked search with LRU caching
    def search_books(self, query):

        with operation_lock:

            query = query.strip().lower()

            if not query:
                return []

            cached_results = self.search_cache.get(query)

            if cached_results is not None:
                return cached_results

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
            )[:10]

            self.search_cache.put(query, results)

            return results
