
import sqlite3

DATABASE_NAME = "shelfspace.db"


def get_connection(db_path=DATABASE_NAME):

    connection = sqlite3.connect(
        db_path,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def initialize_database(db_path=DATABASE_NAME):

    connection = get_connection(db_path)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS books (
                isbn TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS copies (
                copy_id TEXT PRIMARY KEY,
                isbn TEXT NOT NULL,
                is_available INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (isbn) REFERENCES books(isbn)
            );

            CREATE TABLE IF NOT EXISTS loans (
                loan_id TEXT PRIMARY KEY,
                copy_id TEXT NOT NULL,
                borrower_name TEXT NOT NULL,
                due_date TEXT NOT NULL,
                returned INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (copy_id) REFERENCES copies(copy_id)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_active_loan
            ON loans(copy_id)
            WHERE returned = 0;
        """)

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully!")
    print("Tables created: books, copies, loans")
