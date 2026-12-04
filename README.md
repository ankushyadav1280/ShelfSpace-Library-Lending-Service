
# ShelfSpace - Library Lending Service

A layered backend library management system developed
during the SkillMe Software Development Engineering
Internship.

## Project Overview

ShelfSpace provides book management, ranked search,
book checkout, loan tracking, persistent SQLite storage,
LRU caching, and concurrency-safe lending operations
within a single server process.

## Features

### Week 1 - Core Library Service

- Book, Copy and Loan domain models
- In-memory repositories
- Book checkout and return
- Automatic loan due dates
- Custom exception handling
- Automated unit testing

### Week 2 - REST API and Ranked Search

- REST API using FastAPI
- Interactive Swagger documentation
- Case-insensitive book search
- Relevance-based search ranking
- HTTP error handling
- API-level automated testing
- Sample dataset of 20 books

### Week 3 - Persistence and Concurrency

- SQLite database integration
- Configurable storage backend
- Persistent books, copies and loans
- LRU search cache using OrderedDict
- Cache hit and miss counters
- Automatic cache invalidation
- Thread-safe checkout and return
- Double-checkout prevention
- Unique active-loan database constraint
- Temporary SQLite integration testing

## Technology Stack

- Python
- FastAPI
- SQLite
- Uvicorn
- Pytest
- Pydantic
- Git and GitHub
- REST API
- OrderedDict
- Threading

## Project Structure

```text
ShelfSpace/
|-- models.py
|-- store.py
|-- database.py
|-- sqlite_store.py
|-- cache.py
|-- library_service.py
|-- main.py
|-- test_library.py
|-- test_api.py
|-- test_cache.py
|-- test_concurrency.py
|-- test_integration.py
|-- requirements.txt
|-- .gitignore
|-- README.md
```

## System Architecture

```mermaid
flowchart TD
    A[Client / Swagger UI] --> B[FastAPI]
    B --> C[Library Service]
    C --> D[LRU Search Cache]
    C --> E[Concurrency Lock]
    C --> F[Repository Interface]
    F --> G[In-Memory Storage]
    F --> H[SQLite Repositories]
    H --> I[(SQLite Database)]
```

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Run with In-Memory Storage

PowerShell:

```powershell
$env:STORAGE_TYPE="memory"
python -m uvicorn main:app --reload
```

## Run with SQLite Storage

PowerShell:

```powershell
$env:STORAGE_TYPE="sqlite"
python database.py
python -m uvicorn main:app --reload
```

The SQLite database is initialized automatically
when the application starts in SQLite mode.

## API Documentation

Swagger UI:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Welcome message |
| GET | /books | List all books |
| GET | /books/search?q=Python | Ranked book search |
| POST | /checkout | Checkout a book |
| POST | /return/{loan_id} | Return a book |
| GET | /loans/{loan_id} | Get loan details |

## Checkout Request Example

```json
{
  "isbn": "ISBN001",
  "borrower_name": "Student"
}
```

## Search Ranking

- Exact title match: +10 points
- Partial title match: +5 points
- Author match: +3 points

Results are sorted by relevance and limited
to the top 10 matches.

## Database Persistence

SQLite stores data in three tables:

- books
- copies
- loans

Foreign key constraints maintain relationships
between records.

A unique partial index prevents multiple active
loans for the same book copy.

## LRU Cache

The search cache stores up to 100 queries.

- Cache hit: Returns previously stored results
- Cache miss: Retrieves results from the repository
- Eviction: Removes the least recently used entry
- Invalidation: Clears cache after checkout or return

Repeated identical searches avoid unnecessary
database queries.

## Concurrency Safety

A shared threading.RLock protects checkout,
return and search operations within a single
server process.

The concurrency test verifies that two simultaneous
checkout attempts for the last available copy result
in exactly one success and one rejection.

Current limitation: multi-process transaction safety
and atomic database updates require additional
transaction management.

## Automated Testing

| Test Category | Tests |
|---------------|-------|
| Core Library | 6 |
| REST API | 8 |
| LRU Cache | 8 |
| Concurrency | 1 |
| SQLite Integration | 7 |
| Total | 30 |

Run the complete test suite:

```powershell
$env:STORAGE_TYPE="memory"
python -m pytest -v
```

SQLite integration tests use isolated temporary
database files.

## Internship Progress

- [x] Week 1: Core Domain Model
- [x] Week 2: REST API and Ranked Search
- [x] Week 3: Persistence, Caching and Concurrency
- [ ] Week 4: CI, Load Handling and Deployment

## Developed For

SkillMe Software Development Engineering Internship


## Week 4 - CI, Load Handling and Deployment Readiness

- GitHub Actions CI workflow
- Bulk book import REST API
- Set-based ISBN deduplication
- 600-record bulk import testing
- Structured JSON request logging
- Database health monitoring
- 40 automated tests
- Deployment documentation

## Deployment Guide

For installation, environment configuration,
database initialization, production startup
and CI testing, refer to:

[DEPLOY.md](DEPLOY.md)
