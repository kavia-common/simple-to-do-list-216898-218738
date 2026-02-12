"""Database helpers for the To-Do backend.

Uses SQLite for persistence. The DB file location is provided by the SQLITE_DB
environment variable (configured by the database container).
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator


def _get_db_path() -> str:
    """Resolve the SQLite database file path from environment."""
    db_path = os.getenv("SQLITE_DB")
    if not db_path:
        # NOTE: Orchestrator should set SQLITE_DB in the backend environment.
        # We keep a safe local default for dev convenience.
        db_path = os.path.abspath("todo.db")
    return db_path


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    """Yield a sqlite connection with row_factory set to sqlite3.Row."""
    conn = sqlite3.connect(_get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create required tables if they don't exist."""
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS tasks_updated_at
            AFTER UPDATE ON tasks
            FOR EACH ROW
            BEGIN
                UPDATE tasks SET updated_at = datetime('now') WHERE id = OLD.id;
            END;
            """
        )
