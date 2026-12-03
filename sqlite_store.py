
from contextlib import closing
from datetime import date

from models import Book, Copy, Loan
from database import get_connection, DATABASE_NAME


class SqliteBookRepository:

    def __init__(self, db_path=DATABASE_NAME):
        self.db_path = db_path

    def add(self, book):
        with closing(get_connection(self.db_path)) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO books (isbn, title, author)
                    VALUES (?, ?, ?)
                    ON CONFLICT(isbn) DO UPDATE SET
                        title = excluded.title,
                        author = excluded.author
                """, (book.isbn, book.title, book.author))

    def get(self, isbn):
        with closing(get_connection(self.db_path)) as conn:
            row = conn.execute(
                "SELECT * FROM books WHERE isbn = ?",
                (isbn,)
            ).fetchone()

            if row is None:
                return None

            return Book(
                title=row["title"],
                author=row["author"],
                isbn=row["isbn"]
            )

    def list(self):
        with closing(get_connection(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT * FROM books ORDER BY rowid"
            ).fetchall()

            return [
                Book(
                    title=row["title"],
                    author=row["author"],
                    isbn=row["isbn"]
                )
                for row in rows
            ]

    def add_copy(self, copy):
        with closing(get_connection(self.db_path)) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO copies
                    (copy_id, isbn, is_available)
                    VALUES (?, ?, ?)
                    ON CONFLICT(copy_id) DO NOTHING
                """, (
                    copy.copy_id,
                    copy.book.isbn,
                    int(copy.is_available)
                ))

    def _to_copy(self, row):
        return Copy(
            copy_id=row["copy_id"],
            book=Book(
                title=row["title"],
                author=row["author"],
                isbn=row["isbn"]
            ),
            is_available=bool(row["is_available"])
        )

    def get_copy(self, copy_id):
        with closing(get_connection(self.db_path)) as conn:
            row = conn.execute("""
                SELECT c.*, b.title, b.author
                FROM copies c
                JOIN books b ON c.isbn = b.isbn
                WHERE c.copy_id = ?
            """, (copy_id,)).fetchone()

            return self._to_copy(row) if row else None

    def list_copies(self, isbn):
        with closing(get_connection(self.db_path)) as conn:
            rows = conn.execute("""
                SELECT c.*, b.title, b.author
                FROM copies c
                JOIN books b ON c.isbn = b.isbn
                WHERE c.isbn = ?
                ORDER BY c.copy_id
            """, (isbn,)).fetchall()

            return [self._to_copy(row) for row in rows]

    def update_copy(self, copy):
        with closing(get_connection(self.db_path)) as conn:
            with conn:
                conn.execute("""
                    UPDATE copies
                    SET is_available = ?
                    WHERE copy_id = ?
                """, (
                    int(copy.is_available),
                    copy.copy_id
                ))


class SqliteLoanRepository:

    def __init__(self, db_path=DATABASE_NAME):
        self.db_path = db_path

    def add(self, loan):
        with closing(get_connection(self.db_path)) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO loans
                    (loan_id, copy_id, borrower_name,
                     due_date, returned)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    loan.loan_id,
                    loan.copy.copy_id,
                    loan.borrower_name,
                    loan.due_date.isoformat(),
                    int(loan.returned)
                ))

    def _to_loan(self, row):
        return Loan(
            loan_id=row["loan_id"],
            copy=Copy(
                copy_id=row["copy_id"],
                book=Book(
                    title=row["title"],
                    author=row["author"],
                    isbn=row["isbn"]
                ),
                is_available=bool(row["is_available"])
            ),
            borrower_name=row["borrower_name"],
            due_date=date.fromisoformat(row["due_date"]),
            returned=bool(row["returned"])
        )

    def get(self, loan_id):
        with closing(get_connection(self.db_path)) as conn:
            row = conn.execute("""
                SELECT l.*, c.isbn, c.is_available,
                       b.title, b.author
                FROM loans l
                JOIN copies c ON l.copy_id = c.copy_id
                JOIN books b ON c.isbn = b.isbn
                WHERE l.loan_id = ?
            """, (loan_id,)).fetchone()

            return self._to_loan(row) if row else None

    def list(self):
        with closing(get_connection(self.db_path)) as conn:
            rows = conn.execute("""
                SELECT l.*, c.isbn, c.is_available,
                       b.title, b.author
                FROM loans l
                JOIN copies c ON l.copy_id = c.copy_id
                JOIN books b ON c.isbn = b.isbn
            """).fetchall()

            return [self._to_loan(row) for row in rows]

    def update(self, loan):
        with closing(get_connection(self.db_path)) as conn:
            with conn:
                conn.execute("""
                    UPDATE loans
                    SET returned = ?
                    WHERE loan_id = ?
                """, (
                    int(loan.returned),
                    loan.loan_id
                ))
