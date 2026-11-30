
from models import Book, Copy, Loan


class BookRepository:

    def __init__(self):
        self._books = {}
        self._copies = {}

    def add(self, book: Book):
        self._books[book.isbn] = book

    def get(self, isbn: str):
        return self._books.get(isbn)

    def list(self):
        return list(self._books.values())

    def add_copy(self, copy: Copy):
        self._copies[copy.copy_id] = copy

    def get_copy(self, copy_id: str):
        return self._copies.get(copy_id)

    def list_copies(self, isbn: str):
        return [
            copy for copy in self._copies.values()
            if copy.book.isbn == isbn
        ]

    def update_copy(self, copy: Copy):
        self._copies[copy.copy_id] = copy


class LoanRepository:

    def __init__(self):
        self._loans = {}

    def add(self, loan: Loan):
        self._loans[loan.loan_id] = loan

    def get(self, loan_id: str):
        return self._loans.get(loan_id)

    def list(self):
        return list(self._loans.values())

    def update(self, loan: Loan):
        self._loans[loan.loan_id] = loan
