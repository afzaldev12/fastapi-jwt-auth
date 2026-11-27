"""SQLite storage layer: creates the users table and reads/writes users."""
import sqlite3
from typing import Optional

from fastapi import HTTPException

DB_PATH = "users.db"


def init_db() -> None:
    """Create the users table if it doesn't exist yet (runs at app startup)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            username        TEXT PRIMARY KEY,   -- PRIMARY KEY => no duplicates
            hashed_password TEXT NOT NULL,      -- bcrypt hash, never the plain password
            full_name       TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def get_user(username: str) -> Optional[dict]:
    """Return the user as a dict, or None if the username doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    # '?' placeholder => user input is never pasted into the SQL (prevents SQL injection)
    row = conn.execute(
        "SELECT username, hashed_password, full_name FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def create_user(username: str, hashed_password: str, full_name: str = "") -> None:
    """Insert a new user. Raises HTTP 409 if the username is already taken."""
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO users (username, hashed_password, full_name) VALUES (?, ?, ?)",
            (username, hashed_password, full_name),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        # Raised by SQLite when the PRIMARY KEY (username) already exists
        raise HTTPException(status_code=409, detail="Username already taken")
    finally:
        conn.close()