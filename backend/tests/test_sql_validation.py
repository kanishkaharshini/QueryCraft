"""Tests for the SQL validation pipeline."""

import pytest

from app.services.sql_validator import validate_sql
from app.utils.errors import ValidationError


# ─── Valid queries ─────────────────────────────────────────────────────────────

def test_simple_select_passes():
    sql = validate_sql("SELECT * FROM students", known_tables={"students"})
    assert "students" in sql.lower()


def test_select_with_where_passes():
    sql = validate_sql("SELECT name FROM students WHERE age > 20", known_tables={"students"})
    assert sql


def test_select_with_join_passes():
    sql = validate_sql(
        "SELECT s.name, d.name FROM students s JOIN departments d ON s.department_id = d.id",
        known_tables={"students", "departments"},
    )
    assert sql


def test_select_with_group_by_passes():
    sql = validate_sql(
        "SELECT department_id, COUNT(*) FROM students GROUP BY department_id",
        known_tables={"students"},
    )
    assert sql


def test_select_with_order_by_passes():
    sql = validate_sql(
        "SELECT name, cgpa FROM students ORDER BY cgpa DESC LIMIT 5",
        known_tables={"students"},
    )
    assert sql


def test_cte_select_passes():
    sql = validate_sql(
        "WITH top_students AS (SELECT name, cgpa FROM students ORDER BY cgpa DESC LIMIT 10) SELECT * FROM top_students",
        known_tables={"students", "top_students"},
    )
    assert sql


def test_limit_injected_when_missing():
    sql = validate_sql("SELECT * FROM students", known_tables={"students"}, max_rows=50)
    assert "50" in sql or "LIMIT" in sql.upper()


def test_existing_limit_preserved():
    sql = validate_sql("SELECT * FROM students LIMIT 5", known_tables={"students"}, max_rows=100)
    assert "5" in sql


# ─── Forbidden statements ──────────────────────────────────────────────────────

@pytest.mark.parametrize("forbidden_sql", [
    "INSERT INTO students VALUES (1, 'Hacker', 20)",
    "UPDATE students SET name = 'Hacker' WHERE id = 1",
    "DELETE FROM students WHERE id = 1",
    "DROP TABLE students",
    "DROP TABLE IF EXISTS students",
    "CREATE TABLE hack (id INTEGER)",
    "ALTER TABLE students ADD COLUMN hacked TEXT",
    "PRAGMA query_only",
    "ATTACH DATABASE 'other.db' AS other",
])
def test_forbidden_statement_rejected(forbidden_sql):
    with pytest.raises(ValidationError):
        validate_sql(forbidden_sql, known_tables={"students"})


def test_multiple_statements_rejected():
    with pytest.raises(ValidationError):
        validate_sql(
            "SELECT * FROM students; DROP TABLE students",
            known_tables={"students"},
        )


def test_empty_query_rejected():
    with pytest.raises(ValidationError):
        validate_sql("", known_tables={"students"})


def test_whitespace_only_rejected():
    with pytest.raises(ValidationError):
        validate_sql("   ", known_tables={"students"})


# ─── Schema validation ─────────────────────────────────────────────────────────

def test_unknown_table_rejected():
    with pytest.raises(ValidationError, match="do not exist"):
        validate_sql(
            "SELECT * FROM nonexistent_table",
            known_tables={"students", "departments"},
        )


def test_known_table_passes():
    sql = validate_sql(
        "SELECT * FROM students",
        known_tables={"students"},
    )
    assert sql
