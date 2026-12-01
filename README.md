
# ShelfSpace - Library Lending Service

## Project Overview

ShelfSpace is a Python-based library lending backend
developed during the SkillMe SDE Internship.

It follows a clean layered architecture with domain
models, repositories, business logic, REST APIs
and automated testing.

## Features

### Week 1 - Core Domain Model
- Book, Copy and Loan dataclasses
- In-memory repositories
- Book checkout and return
- Automatic 14-day loan due date
- Unique loan ID generation
- Custom exception handling
- Double return prevention
- Automated unit testing

### Week 2 - REST API and Ranked Search
- REST API using FastAPI
- Interactive Swagger documentation
- Relevance-based book search
- Case-insensitive search
- Descending score-based sorting
- Top 10 search results
- 20 sample books with physical copies
- HTTP 404 and 409 error handling
- Automated API testing

## Tech Stack

- Python
- FastAPI
- Uvicorn
- Pydantic
- Pytest
- HTTPX
- Git and GitHub

## Project Structure

    ShelfSpace/
    |-- models.py
    |-- store.py
    |-- library_service.py
    |-- main.py
    |-- test_library.py
    |-- test_api.py
    |-- requirements.txt
    |-- README.md
    |-- .gitignore

## Architecture

    Client / Swagger UI
            |
        REST API
            |
       Service Layer
            |
     Repository Layer
            |
      In-Memory Store

## Installation

    python -m pip install -r requirements.txt

## Run Application

    python -m uvicorn main:app --reload

## API Documentation

Swagger UI:
http://127.0.0.1:8000/docs

ReDoc:
http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Home |
| GET | /books | List all books |
| POST | /checkout | Borrow a book |
| POST | /return/{loan_id} | Return a book |
| GET | /loans/{loan_id} | Get loan details |
| GET | /books/search?q=Python | Search books |

## Example Checkout Request

POST /checkout

    {
        "isbn": "ISBN001",
        "borrower_name": "Student"
    }

## Example Search Request

GET /books/search?q=Python

## Search Ranking Algorithm

- Exact title match: +10 points
- Partial title match: +5 points
- Author match: +3 points

Results are sorted by relevance score in descending
order. A maximum of 10 results are returned.

## HTTP Status Codes

- 200: Successful request
- 404: Loan not found
- 409: No available copy or already returned loan
- 422: Request validation error

## Automated Testing

Run all tests:

    python -m pytest -v

Run unit tests:

    python -m pytest test_library.py -v

Run API tests:

    python -m pytest test_api.py -v

## Test Summary

- Week 1 Unit Tests: 6
- Week 2 API Tests: 8
- Total Automated Tests: 14

## Future Enhancements

- SQLite database persistence
- LRU search caching
- Concurrency safety
- GitHub Actions CI
- Bulk book import
- Deployment readiness

## Internship

Organization: SkillMe
Domain: Software Development Engineering
Milestone: Week 2

## Author

Ankush Yadav
