"""Tests for query execution endpoint and service."""

import pytest


# ─── API endpoint tests ────────────────────────────────────────────────────────

def test_execute_valid_select(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT id, name FROM students LIMIT 5",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["row_count"] > 0
    assert "id" in data["columns"]
    assert "name" in data["columns"]


def test_execute_returns_actual_rows(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT COUNT(*) as total FROM students",
    })
    data = response.json()
    assert data["success"] is True
    assert data["rows"][0][0] >= 30


def test_execute_with_where_clause(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT name, age FROM students WHERE age > 20",
    })
    data = response.json()
    assert data["success"] is True
    for row in data["rows"]:
        assert row[1] > 20


def test_execute_join_query(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT s.name, d.name FROM students s JOIN departments d ON s.department_id = d.id LIMIT 5",
    })
    data = response.json()
    assert data["success"] is True
    assert len(data["columns"]) == 2


def test_execute_group_by_query(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT department_id, COUNT(*) as cnt FROM students GROUP BY department_id",
    })
    data = response.json()
    assert data["success"] is True
    assert data["row_count"] > 0


def test_execute_returns_execution_time(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT id FROM students LIMIT 1",
    })
    data = response.json()
    assert "execution_time_ms" in data
    assert data["execution_time_ms"] >= 0


def test_execute_empty_result(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT * FROM students WHERE age > 999",
    })
    data = response.json()
    assert data["success"] is True
    assert data["row_count"] == 0
    assert data["rows"] == []


def test_execute_insert_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "INSERT INTO students VALUES (999, 'Hacker', 25, 'hack@test.com', 1, 2024, 3.0)",
    })
    assert response.status_code == 422


def test_execute_update_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "UPDATE students SET name = 'Hacked' WHERE id = 1",
    })
    assert response.status_code == 422


def test_execute_delete_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "DELETE FROM students WHERE id = 1",
    })
    assert response.status_code == 422


def test_execute_drop_table_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "DROP TABLE students",
    })
    assert response.status_code == 422


def test_execute_pragma_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "PRAGMA foreign_keys",
    })
    assert response.status_code == 422


def test_execute_multiple_statements_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT * FROM students; DROP TABLE students",
    })
    assert response.status_code == 422


def test_execute_nonexistent_table_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "university",
        "sql": "SELECT * FROM nonexistent_table",
    })
    assert response.status_code == 422


def test_execute_invalid_database_id_rejected(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "evil_db",
        "sql": "SELECT 1",
    })
    assert response.status_code in (400, 422)


def test_execute_company_database(test_client):
    response = test_client.post("/api/query/execute", json={
        "database_id": "company",
        "sql": "SELECT id, name, salary FROM employees LIMIT 5",
    })
    data = response.json()
    assert data["success"] is True
    assert data["row_count"] > 0
