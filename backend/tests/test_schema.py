"""Tests for schema and database endpoints."""

import pytest


def test_list_databases_returns_two(test_client):
    response = test_client.get("/api/databases")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_databases_contain_university_and_company(test_client):
    data = test_client.get("/api/databases").json()
    ids = [d["id"] for d in data]
    assert "university" in ids
    assert "company" in ids


def test_databases_have_nonzero_table_count(test_client):
    data = test_client.get("/api/databases").json()
    for db in data:
        assert db["table_count"] > 0, f"{db['id']} has no tables"


def test_university_schema_returns_tables(test_client):
    response = test_client.get("/api/databases/university/schema")
    assert response.status_code == 200
    data = response.json()
    table_names = [t["name"] for t in data["tables"]]
    for expected in ["students", "departments", "courses", "professors", "enrollments"]:
        assert expected in table_names, f"Missing table: {expected}"


def test_company_schema_returns_tables(test_client):
    response = test_client.get("/api/databases/company/schema")
    assert response.status_code == 200
    data = response.json()
    table_names = [t["name"] for t in data["tables"]]
    for expected in ["employees", "departments", "projects", "employee_projects"]:
        assert expected in table_names, f"Missing table: {expected}"


def test_schema_columns_have_required_fields(test_client):
    data = test_client.get("/api/databases/university/schema").json()
    students_table = next(t for t in data["tables"] if t["name"] == "students")
    for col in students_table["columns"]:
        assert "name" in col
        assert "type" in col
        assert "primary_key" in col
        assert "nullable" in col


def test_schema_students_has_primary_key(test_client):
    data = test_client.get("/api/databases/university/schema").json()
    students = next(t for t in data["tables"] if t["name"] == "students")
    pk_cols = [c for c in students["columns"] if c["primary_key"]]
    assert len(pk_cols) >= 1


def test_schema_students_has_foreign_key(test_client):
    data = test_client.get("/api/databases/university/schema").json()
    students = next(t for t in data["tables"] if t["name"] == "students")
    fk_cols = [c for c in students["columns"] if c.get("foreign_key")]
    assert len(fk_cols) >= 1


def test_schema_has_row_counts(test_client):
    data = test_client.get("/api/databases/university/schema").json()
    students = next(t for t in data["tables"] if t["name"] == "students")
    assert students["row_count"] >= 30  # We seeded at least 30 students


def test_invalid_database_id_returns_400(test_client):
    response = test_client.get("/api/databases/invalid_db/schema")
    assert response.status_code == 400


def test_tables_endpoint_returns_list(test_client):
    response = test_client.get("/api/databases/university/tables")
    assert response.status_code == 200
    data = response.json()
    assert "tables" in data
    assert isinstance(data["tables"], list)
    assert len(data["tables"]) > 0
