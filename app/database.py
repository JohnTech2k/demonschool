from contextlib import contextmanager
from typing import Iterator

import pymysql
from pymysql.cursors import DictCursor

from app.config import settings


class MySQLConnection:
    """Small compatibility layer for the existing SQLite-style queries."""

    def __init__(self):
        self.connection = pymysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=False,
        )

    def execute(self, query: str, params=None):
        cursor = self.connection.cursor()
        cursor.execute(query.replace("?", "%s"), params or ())
        return cursor

    def commit(self):
        self.connection.commit()

    def close(self):
        self.connection.close()


def init_db() -> None:
    """Create the students table if it does not already exist."""
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                class_name VARCHAR(255) NOT NULL,
                parent_email VARCHAR(254) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        conn.commit()


@contextmanager
def get_db() -> Iterator[MySQLConnection]:
    """Provide a MySQL connection."""
    conn = MySQLConnection()
    try:
        yield conn
    finally:
        conn.close()
