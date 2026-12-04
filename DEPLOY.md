
# ShelfSpace - Deployment Guide

## 1. Overview

ShelfSpace is a library lending backend service built
with Python, FastAPI, SQLite and REST APIs.

The application supports:

- Book checkout and return
- Ranked book search
- SQLite persistence
- In-memory storage
- LRU caching
- Concurrency protection
- Bulk book import
- Set-based deduplication
- Structured request logging
- Health monitoring
- Automated testing
- GitHub Actions CI

## 2. System Requirements

- Python 3.12 recommended
- Git
- pip
- Windows, Linux or macOS

SQLite is included with Python.

## 3. Clone the Repository

```bash
git clone https://github.com/ankushyadav1280/ShelfSpace-Library-Lending-Service.git

cd ShelfSpace-Library-Lending-Service
```

## 4. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 5. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 6. Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| STORAGE_TYPE | memory | Storage backend: memory or sqlite |
| DB_PATH | shelfspace.db | SQLite database file path |

### Windows PowerShell

```powershell
$env:STORAGE_TYPE="sqlite"
$env:DB_PATH="shelfspace.db"
```

### Linux/macOS

```bash
export STORAGE_TYPE=sqlite
export DB_PATH=shelfspace.db
```

## 7. Database Setup and Migrations

Initialize the SQLite database using:

```bash
python -c "import os; from database import initialize_database; initialize_database(os.getenv('DB_PATH', 'shelfspace.db'))"
```

The database setup creates:

- books table
- copies table
- loans table
- Unique active-loan index

Database initialization also runs automatically when
the application starts in SQLite mode.

The current schema setup is idempotent. A separate
versioned migration system is not implemented.

## 8. Development Mode

```bash
python -m uvicorn main:app --reload
```

Swagger API documentation:

http://127.0.0.1:8000/docs

ReDoc documentation:

http://127.0.0.1:8000/redoc

## 9. Production Startup

Configure SQLite storage and a persistent database
path before starting the service.

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1 --no-access-log
```

Production startup does not use the reload flag.

Use a single worker because the current concurrency
lock and LRU cache are process-local.

For public deployment, configure authentication,
HTTPS, a reverse proxy and appropriate access controls.

## 10. API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Home endpoint |
| GET | /books | List books |
| POST | /checkout | Checkout a book |
| POST | /return/{loan_id} | Return a book |
| GET | /loans/{loan_id} | Get loan details |
| GET | /books/search | Ranked search |
| POST | /books/import | Bulk import books |
| GET | /health | Service health check |

## 11. Health Monitoring

Open:

http://127.0.0.1:8000/health

Example response:

```json
{
  "status": "healthy",
  "service": "ShelfSpace Library API",
  "version": "2.1.0",
  "storage": "sqlite",
  "database": "connected",
  "cache": {
    "hits": 0,
    "misses": 0,
    "size": 0,
    "max_size": 100
  }
}
```

HTTP status codes:

- 200: Service healthy
- 503: Database unavailable

In memory mode, database status is not_applicable.

## 12. Structured Logging

Each HTTP request produces a JSON log containing:

- Timestamp
- Request method
- Request path
- HTTP status code
- Request duration in milliseconds

Example:

```json
{
  "timestamp": "2026-12-04T05:30:00+00:00",
  "method": "GET",
  "path": "/health",
  "status_code": 200,
  "duration_ms": 2.45
}
```

Logs are written to the console and can be collected
by the deployment environment.

## 13. Bulk Import and Performance

The bulk import endpoint uses a Python set for
efficient ISBN deduplication.

Average set membership complexity: O(1).

The automated bulk import test processes:

- Total records: 600
- Unique books: 500
- Duplicate records: 100

The in-memory load test uses a five-second
execution-time threshold.

Each imported book receives one available copy.

## 14. Run Automated Tests

Windows PowerShell:

```powershell
$env:STORAGE_TYPE="memory"
python -m pytest -v
```

Linux/macOS:

```bash
STORAGE_TYPE=memory python -m pytest -v
```

### Test Suite

| Test Category | Tests |
|---------------|------:|
| Core Library | 6 |
| REST API | 8 |
| LRU Cache | 8 |
| Concurrency | 1 |
| SQLite Integration | 7 |
| Bulk Import | 7 |
| Health Check | 3 |
| Total | 40 |

SQLite integration tests use temporary databases.

### Run Bulk Import Performance Test

```bash
python -m pytest test_bulk_import.py -v -s
```

## 15. Continuous Integration

GitHub Actions workflow:

.github/workflows/python-ci.yml

The CI pipeline:

1. Checks out the repository.
2. Configures Python 3.12.
3. Installs project dependencies.
4. Runs the complete pytest suite.
5. Reports test success or failure.

The workflow runs on pushes, pull requests
and manual workflow dispatch.

CI Dashboard:

https://github.com/ankushyadav1280/ShelfSpace-Library-Lending-Service/actions

## 16. Database Backup

Store the SQLite database on a persistent volume
when deploying the application.

Stop the application before copying the database
file for an offline backup.

Do not commit database files containing user
or borrower information to GitHub.

## 17. Known Limitations

- Concurrency locks are process-local.
- Multi-worker deployment requires stronger
  database transaction management.
- Bulk imports are not fully atomic.
- Authentication and authorization are not implemented.
- Rate limiting is not implemented.
- SQLite load performance has not been benchmarked.
- Public production hosting requires additional
  security configuration.

## 18. Deployment Checklist

- Install project dependencies.
- Configure environment variables.
- Initialize SQLite database.
- Run the complete test suite.
- Start the service with one worker.
- Verify the health endpoint.
- Verify structured request logs.
- Test checkout, return, search and bulk import.
- Verify GitHub Actions CI status.
- Configure persistent storage and backups.

## 19. Project Information

Project: ShelfSpace - Library Lending Service

Internship: SkillMe Software Development Engineering

Technology Stack:

Python, FastAPI, SQLite, Pytest, REST API,
LRU Cache, Git, GitHub Actions and Uvicorn.
