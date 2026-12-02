"""
Read-only SQLite query execution with safety guards.

Execution safeguards:
- Read-only URI connection (?mode=ro)
- PRAGMA query_only = 1
- SQLite authorizer that denies all non-read operations
- Progress handler for query timeout
- Row count cap
"""

import logging
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.config import settings
from app.utils.errors import DatabaseError, ExecutionError, TimeoutError

logger = logging.getLogger(__name__)

# Global flag used by the timeout progress handler
_query_timed_out = False


def _make_timeout_handler(deadline: float):
    """Return a progress handler that interrupts the query after the deadline."""
    def _handler():
        if time.monotonic() > deadline:
            return 1  # Non-zero return interrupts SQLite
        return 0
    return _handler


def _read_only_authorizer(action_code: int, arg1, arg2, db_name, trigger_name) -> int:
    """
    SQLite authorizer permitting only read operations.

    SQLITE_SELECT (21), SQLITE_READ (20), and SQLITE_FUNCTION (31) are allowed.
    Everything else is denied.
    """
    ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
    if action_code in ALLOWED:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def execute_query(
    sql: str,
    db_path: str,
    max_rows: Optional[int] = None,
    timeout_seconds: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Execute a validated read-only SQL query.

    Args:
        sql: Validated SELECT SQL string.
        db_path: Absolute or relative path to the SQLite database file.
        max_rows: Maximum rows to return (defaults to settings.max_query_rows).
        timeout_seconds: Execution timeout (defaults to settings.query_timeout_seconds).

    Returns:
        Dict with keys: columns, rows, row_count, execution_time_ms, success, error.
    """
    max_rows = max_rows or settings.max_query_rows
    timeout_seconds = timeout_seconds or settings.query_timeout_seconds

    abs_path = Path(db_path).resolve()
    if not abs_path.exists():
        raise DatabaseError("Database file not found.")

    start_time = time.monotonic()
    deadline = start_time + timeout_seconds

    try:
        uri = f"file:{abs_path}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
        conn.execute("PRAGMA query_only = 1")
        conn.set_authorizer(_read_only_authorizer)
        conn.set_progress_handler(_make_timeout_handler(deadline), 500)

        try:
            cursor = conn.execute(sql)
            columns = [description[0] for description in cursor.description or []]
            rows = cursor.fetchmany(max_rows)
            row_count = len(rows)
        except sqlite3.OperationalError as exc:
            error_msg = str(exc)
            if "interrupted" in error_msg.lower():
                raise TimeoutError(
                    f"Query exceeded the {timeout_seconds}s time limit."
                ) from exc
            # Sanitize operational errors – don't expose file paths or internals
            safe_msg = "Query execution failed. Check that your SQL references valid columns and tables."
            logger.error("SQLite operational error: %s", error_msg)
            raise ExecutionError(safe_msg) from exc
        except sqlite3.DatabaseError as exc:
            logger.error("SQLite database error: %s", exc)
            raise ExecutionError("An unexpected database error occurred.") from exc
        finally:
            conn.close()

        execution_time_ms = (time.monotonic() - start_time) * 1000

        # Serialize rows to plain lists for JSON serialization
        serialized_rows = [list(row) for row in rows]

        return {
            "columns": columns,
            "rows": serialized_rows,
            "row_count": row_count,
            "execution_time_ms": round(execution_time_ms, 2),
            "success": True,
            "error": None,
        }

    except (TimeoutError, ExecutionError, DatabaseError):
        raise
    except Exception as exc:
        logger.error("Unexpected execution error: %s", exc, exc_info=True)
        raise ExecutionError("An unexpected error occurred during query execution.") from exc
