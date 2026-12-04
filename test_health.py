
import sqlite3

from fastapi.testclient import TestClient

import main

from database import initialize_database


client = TestClient(main.app)


def test_health_memory(monkeypatch):

    monkeypatch.setattr(
        main, "STORAGE_TYPE", "memory"
    )

    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["storage"] == "memory"
    assert data["database"] == "not_applicable"
    assert "size" in data["cache"]


def test_health_sqlite(tmp_path, monkeypatch):

    db_path = str(tmp_path / "health.db")

    initialize_database(db_path)

    monkeypatch.setattr(
        main, "STORAGE_TYPE", "sqlite"
    )

    monkeypatch.setattr(
        main, "DB_PATH", db_path
    )

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"

    assert response.json()["database"] == "connected"


def test_health_database_failure(monkeypatch):

    monkeypatch.setattr(
        main, "STORAGE_TYPE", "sqlite"
    )

    def failed_connection(*args, **kwargs):

        raise sqlite3.OperationalError(
            "Database unavailable"
        )

    monkeypatch.setattr(
        main,
        "get_connection",
        failed_connection
    )

    response = client.get("/health")

    assert response.status_code == 503

    assert response.json()["status"] == "unhealthy"

    assert response.json()["database"] == "disconnected"
