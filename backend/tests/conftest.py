"""Shared test fixtures for QueryCraft backend tests."""

import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def temp_db_dir():
    """Create a temporary directory for test databases."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture(scope="session")
def seeded_db_paths(temp_db_dir):
    """Create and seed both sample databases in the temp directory."""
    uni_path = str(Path(temp_db_dir) / "university.db")
    company_path = str(Path(temp_db_dir) / "company.db")

    from app.database.seed import ensure_databases
    ensure_databases(uni_path, company_path)

    return {"university": uni_path, "company": company_path}


@pytest.fixture(scope="session")
def test_client(seeded_db_paths):
    """Return a FastAPI TestClient with test database paths configured."""
    # Patch settings before creating the app
    os.environ["UNIVERSITY_DB_PATH"] = seeded_db_paths["university"]
    os.environ["COMPANY_DB_PATH"] = seeded_db_paths["company"]
    os.environ["GEMINI_API_KEY"] = ""  # Force fallback mode in tests

    from app.main import create_app
    app = create_app()
    with TestClient(app) as client:
        yield client
