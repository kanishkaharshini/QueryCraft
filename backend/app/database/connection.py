"""Database engine factory and read-only connection helper."""

import sqlite3
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import CompanyBase, UniversityBase


def get_engine(db_path: str):
    """Create a read-write SQLAlchemy engine for database management."""
    abs_path = Path(db_path).resolve()
    abs_path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(
        f"sqlite:///{abs_path}",
        connect_args={"check_same_thread": False},
    )


def get_university_engine(db_path: str):
    engine = get_engine(db_path)
    UniversityBase.metadata.create_all(engine)
    return engine


def get_company_engine(db_path: str):
    engine = get_engine(db_path)
    CompanyBase.metadata.create_all(engine)
    return engine


def get_read_only_connection(db_path: str) -> sqlite3.Connection:
    """
    Open a read-only SQLite connection with safety guards.

    - URI mode with ?mode=ro enforces OS-level read-only access.
    - PRAGMA query_only=1 prevents any write operations.
    - The authorizer blocks write and schema operations at the SQLite level.
    """
    abs_path = Path(db_path).resolve()
    uri = f"file:{abs_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    conn.execute("PRAGMA query_only = 1")
    conn.set_authorizer(_read_only_authorizer)
    return conn


def _read_only_authorizer(action_code: int, arg1, arg2, db_name, trigger_name) -> int:
    """
    SQLite authorizer that permits only read operations.

    Returns SQLITE_OK for safe read operations and SQLITE_DENY for everything else.
    """
    # Allowed: SELECT (21), READ (20), FUNCTION (31)
    ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
    if action_code in ALLOWED:
        return sqlite3.SQLITE_OK
    # Deny everything else (INSERT, UPDATE, DELETE, DDL, PRAGMA, ATTACH, etc.)
    return sqlite3.SQLITE_DENY
