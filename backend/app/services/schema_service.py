"""Schema introspection service – reads actual SQLite metadata."""

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.utils.errors import DatabaseError, InvalidDatabaseError


VALID_DATABASE_IDS = {"university", "company"}


def _get_conn(db_path: str) -> sqlite3.Connection:
    abs_path = Path(db_path).resolve()
    if not abs_path.exists():
        raise DatabaseError("Database file not found.")
    conn = sqlite3.connect(f"file:{abs_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def get_tables(db_path: str) -> List[str]:
    """Return all table names in the database."""
    conn = _get_conn(db_path)
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        return [row["name"] for row in rows]
    finally:
        conn.close()


def get_table_row_count(conn: sqlite3.Connection, table: str) -> int:
    try:
        result = conn.execute(f"SELECT COUNT(*) FROM \"{table}\"").fetchone()
        return result[0] if result else 0
    except Exception:
        return 0


def get_foreign_keys(conn: sqlite3.Connection, table: str) -> Dict[str, Dict]:
    """Return a dict mapping column_name → {table, column} for foreign keys."""
    rows = conn.execute(f"PRAGMA foreign_key_list(\"{table}\")").fetchall()
    fk_map: Dict[str, Dict] = {}
    for row in rows:
        fk_map[row["from"]] = {"table": row["table"], "column": row["to"]}
    return fk_map


def get_schema(db_path: str) -> List[Dict[str, Any]]:
    """
    Return full schema information for every table.

    Returns a list of table dicts, each with:
    - name, row_count
    - columns: list of column dicts with name, type, primary_key, nullable, foreign_key
    """
    conn = _get_conn(db_path)
    try:
        tables = get_tables(db_path)
        result = []
        for table in tables:
            row_count = get_table_row_count(conn, table)
            fk_map = get_foreign_keys(conn, table)

            columns_info = conn.execute(f"PRAGMA table_info(\"{table}\")").fetchall()
            columns = []
            for col in columns_info:
                col_name = col["name"]
                columns.append({
                    "name": col_name,
                    "type": col["type"] or "TEXT",
                    "primary_key": bool(col["pk"]),
                    "nullable": not bool(col["notnull"]) and not bool(col["pk"]),
                    "foreign_key": fk_map.get(col_name),
                })
            result.append({
                "name": table,
                "row_count": row_count,
                "columns": columns,
            })
        return result
    finally:
        conn.close()


def get_schema_context_for_ai(db_path: str) -> str:
    """
    Build a compact, human-readable schema string for the AI prompt.
    Format:
        TABLE students
          - id (INTEGER) PK
          - name (TEXT) NOT NULL
          - department_id (INTEGER) FK→departments.id
    """
    tables = get_schema(db_path)
    lines = []
    for table in tables:
        lines.append(f"TABLE {table['name']} ({table['row_count']} rows)")
        for col in table["columns"]:
            flags = []
            if col["primary_key"]:
                flags.append("PK")
            if not col["nullable"] and not col["primary_key"]:
                flags.append("NOT NULL")
            if col["foreign_key"]:
                fk = col["foreign_key"]
                flags.append(f"FK→{fk['table']}.{fk['column']}")
            flag_str = " " + ", ".join(flags) if flags else ""
            lines.append(f"  - {col['name']} ({col['type']}){flag_str}")
    return "\n".join(lines)
