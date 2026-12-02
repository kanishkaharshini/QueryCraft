"""Database listing endpoint."""

from typing import List

from fastapi import APIRouter

from app.config import settings
from app.schemas.response import DatabaseInfo
from app.services import schema_service

router = APIRouter()

_DATABASE_METADATA = {
    "university": {
        "name": "University Database",
        "description": "Student records, courses, professors, departments, and enrollments.",
    },
    "company": {
        "name": "Company Database",
        "description": "Employees, departments, projects, and project assignments.",
    },
}


@router.get("/databases", response_model=List[DatabaseInfo], tags=["Databases"])
async def list_databases():
    """Returns the available sample databases."""
    result = []
    for db_id, meta in _DATABASE_METADATA.items():
        db_path = settings.get_db_path(db_id)
        try:
            tables = schema_service.get_tables(db_path)
            table_count = len(tables)
        except Exception:
            table_count = 0
        result.append(
            DatabaseInfo(
                id=db_id,
                name=meta["name"],
                table_count=table_count,
                description=meta["description"],
            )
        )
    return result
