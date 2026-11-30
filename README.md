
# ShelfSpace - Library Lending Service

## Project Overview
ShelfSpace is a Python-based library lending backend
developed during the SkillMe SDE Internship.

The project follows a layered architecture with
separate domain models, repositories, business logic
and automated unit tests.

## Features
- Book and physical copy management
- In-memory data storage
- Book checkout and return functionality
- Automatic 14-day loan due date
- Unique loan ID generation
- Custom exception handling
- Double checkout prevention
- Double return prevention
- Automated unit testing

## Tech Stack
- Python
- Dataclasses
- Python Dictionaries
- Pytest
- Git and GitHub

## Project Structure

    ShelfSpace/
    |-- models.py
    |-- store.py
    |-- library_service.py
    |-- test_library.py
    |-- requirements.txt
    |-- README.md

## Architecture

    Domain Models
         |
    Repository Layer
         |
    Service Layer
         |
    Automated Testing

## Installation

    pip install -r requirements.txt

## Run Tests

    python -m pytest -v

## Test Results
- Successful checkout
- No available copies
- Successful return
- Already returned loan
- Invalid loan ID
- Checkout after return

Total Test Cases: 6

## Future Enhancements
- REST API integration
- Ranked book search
- SQLite database
- LRU caching
- Concurrency safety
- GitHub Actions CI/CD

## Internship
Organization: SkillMe
Domain: Software Development Engineering
Milestone: Week 1

## Author
Ankush Yadav
