"""SQLite persistence helpers for lead records."""

import sqlite3
from pathlib import Path
from typing import Any

from app.config import settings


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection and return rows as mapping-like objects."""
    db_path = Path(settings.database_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create the leads table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                priority TEXT NOT NULL CHECK(priority IN ('low', 'medium', 'high')),
                score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
                summary TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def create_lead(data: dict[str, Any]) -> dict[str, Any]:
    """Insert a qualified lead and return the stored record."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO leads (name, email, message, priority, score, summary, source)
            VALUES (:name, :email, :message, :priority, :score, :summary, :source)
            """,
            data,
        )
        lead_id = cursor.lastrowid
        row = connection.execute(
            "SELECT * FROM leads WHERE id = ?", (lead_id,)
        ).fetchone()
    if row is None:
        raise RuntimeError("Lead was inserted but could not be retrieved.")
    return dict(row)


def list_leads(limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
    """Return leads newest first with bounded pagination."""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM leads ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


def get_lead(lead_id: int) -> dict[str, Any] | None:
    """Return one lead, or None when it does not exist."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM leads WHERE id = ?", (lead_id,)
        ).fetchone()
    return dict(row) if row else None
