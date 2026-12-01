
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from models import Book, Copy
from store import BookRepository, LoanRepository

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)


app = FastAPI(
    title="ShelfSpace Library API",
    description="Library Lending Service REST API",
    version="1.0.0"
)


# Initialize repositories
book_repo = BookRepository()
loan_repo = LoanRepository()

library = LibraryService(book_repo, loan_repo)

# Sample dataset - 20 books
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


# Add books and copies to repository
for index, (title, author, isbn) in enumerate(
    sample_books, start=1
):
    book = Book(
        title=title,
        author=author,
        isbn=isbn
    )

    book_repo.add(book)

    book_repo.add_copy(
        Copy(
            copy_id=f"COPY{index:03d}",
            book=book
        )
    )



# Request model
class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


# Exception handlers
@app.exception_handler(NoCopyAvailableError)
async def no_copy_handler(
    request: Request, exc: NoCopyAvailableError
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


@app.exception_handler(LoanNotFoundError)
async def loan_not_found_handler(
    request: Request, exc: LoanNotFoundError
):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


@app.exception_handler(LoanAlreadyReturnedError)
async def already_returned_handler(
    request: Request, exc: LoanAlreadyReturnedError
):
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


# API endpoints
@app.get("/")
def home():
    return {
        "message": "Welcome to ShelfSpace Library API"
    }


@app.get("/books")
def get_books():
    return book_repo.list()


@app.post("/checkout")
def checkout(request: CheckoutRequest):
    return library.checkout(
        request.isbn,
        request.borrower_name
    )


@app.post("/return/{loan_id}")
def return_book(loan_id: str):
    return library.return_copy(loan_id)


@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    loan = loan_repo.get(loan_id)

    if loan is None:
        raise LoanNotFoundError(
            f"Loan not found: {loan_id}"
        )

    return loan
@app.get("/books/search")
def search_books(q: str):
    return library.search_books(q)