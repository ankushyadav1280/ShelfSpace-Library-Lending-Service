
import os
import sqlite3

from uuid import uuid4
from contextlib import closing

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from models import Book, Copy
from store import BookRepository, LoanRepository

from database import (
    initialize_database,
    get_connection,
    DATABASE_NAME
)

from sqlite_store import (
    SqliteBookRepository,
    SqliteLoanRepository
)

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError,
    operation_lock
)

from logger import request_logging_middleware


# Initialize FastAPI
app = FastAPI(
    title="ShelfSpace Library API",
    description="Library Lending Service REST API",
    version="2.1.0"
)


# Register structured logging middleware
app.middleware("http")(
    request_logging_middleware
)


# Storage configuration
STORAGE_TYPE = os.getenv(
    "STORAGE_TYPE", "memory"
).lower()

DB_PATH = os.getenv("DB_PATH", DATABASE_NAME)


if STORAGE_TYPE == "sqlite":

    initialize_database(DB_PATH)

    book_repo = SqliteBookRepository(DB_PATH)
    loan_repo = SqliteLoanRepository(DB_PATH)

else:

    book_repo = BookRepository()
    loan_repo = LoanRepository()


library = LibraryService(book_repo, loan_repo)


# Sample dataset
sample_books = [
    ("Python Programming", "John Smith", "ISBN001"),
    ("Python", "David Miller", "ISBN002"),
    ("Advanced Python", "Mark Wilson", "ISBN003"),
    ("Learning Python", "John Smith", "ISBN004"),
    ("Java Programming", "Robert Martin", "ISBN005"),
    ("Java", "James Gosling", "ISBN006"),
    ("Data Structures", "Robert Martin", "ISBN007"),
    ("Algorithms", "Thomas Brown", "ISBN008"),
    ("Machine Learning", "James Python", "ISBN009"),
    ("Deep Learning", "David Miller", "ISBN010"),
    ("Artificial Intelligence", "John Smith", "ISBN011"),
    ("Python for Data Science", "Sarah Wilson", "ISBN012"),
    ("Database Management", "Mark Wilson", "ISBN013"),
    ("SQL Programming", "David Miller", "ISBN014"),
    ("Web Development", "James Brown", "ISBN015"),
    ("Software Engineering", "Robert Martin", "ISBN016"),
    ("Computer Networks", "Thomas Brown", "ISBN017"),
    ("Operating Systems", "John Smith", "ISBN018"),
    ("Python Automation", "Sarah Wilson", "ISBN019"),
    ("Cloud Computing", "Mark Wilson", "ISBN020")
]


# Seed sample books
for index, (title, author, isbn) in enumerate(
    sample_books, start=1
):

    book = Book(
        title=title,
        author=author,
        isbn=isbn
    )

    if book_repo.get(isbn) is None:

        book_repo.add(book)

    copy_id = f"COPY{index:03d}"

    if book_repo.get_copy(copy_id) is None:

        book_repo.add_copy(
            Copy(
                copy_id=copy_id,
                book=book
            )
        )


# Request models
class CheckoutRequest(BaseModel):

    isbn: str
    borrower_name: str


class BookImportRequest(BaseModel):

    title: str
    author: str
    isbn: str


# Exception handlers
@app.exception_handler(NoCopyAvailableError)
async def no_copy_handler(
    request: Request,
    exc: NoCopyAvailableError
):

    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


@app.exception_handler(LoanNotFoundError)
async def loan_not_found_handler(
    request: Request,
    exc: LoanNotFoundError
):

    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


@app.exception_handler(LoanAlreadyReturnedError)
async def already_returned_handler(
    request: Request,
    exc: LoanAlreadyReturnedError
):

    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


# Home endpoint
@app.get("/")
def home():

    return {
        "message": "Welcome to ShelfSpace Library API"
    }


# List books
@app.get("/books")
def get_books():

    return book_repo.list()


# Checkout book
@app.post("/checkout")
def checkout(request: CheckoutRequest):

    return library.checkout(
        request.isbn,
        request.borrower_name
    )


# Return book
@app.post("/return/{loan_id}")
def return_book(loan_id: str):

    return library.return_copy(loan_id)


# Get loan details
@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):

    loan = loan_repo.get(loan_id)

    if loan is None:

        raise LoanNotFoundError(
            f"Loan not found: {loan_id}"
        )

    return loan


# Ranked search
@app.get("/books/search")
def search_books(q: str):

    return library.search_books(q)


# Bulk import with set-based deduplication
@app.post("/books/import")
def import_books(books: list[BookImportRequest]):

    added = 0
    skipped = 0

    with operation_lock:

        seen_isbns = {
            book.isbn for book in book_repo.list()
        }

        try:

            for item in books:

                if item.isbn in seen_isbns:

                    skipped += 1
                    continue

                book = Book(
                    title=item.title,
                    author=item.author,
                    isbn=item.isbn
                )

                book_repo.add(book)

                book_repo.add_copy(
                    Copy(
                        copy_id=str(uuid4()),
                        book=book
                    )
                )

                seen_isbns.add(item.isbn)

                added += 1

        finally:

            library.search_cache.clear()

    return {
        "message": "Bulk import completed",
        "total_received": len(books),
        "added": added,
        "skipped": skipped
    }


# Health check endpoint
@app.get("/health")
def health_check():

    database_status = "not_applicable"

    healthy = True

    if STORAGE_TYPE == "sqlite":

        try:

            with closing(
                get_connection(DB_PATH)
            ) as connection:

                for table in ("books", "copies", "loans"):

                    connection.execute(
                        f"SELECT 1 FROM {table} LIMIT 1"
                    ).fetchone()

            database_status = "connected"

        except sqlite3.Error:

            database_status = "disconnected"

            healthy = False

    cache_stats = library.search_cache.stats()

    result = {
        "status": "healthy" if healthy else "unhealthy",
        "service": "ShelfSpace Library API",
        "version": app.version,
        "storage": STORAGE_TYPE,
        "database": database_status,
        "cache": cache_stats
    }

    return JSONResponse(
        status_code=200 if healthy else 503,
        content=result
    )
