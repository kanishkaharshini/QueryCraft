"""Schema retrieval endpoints."""

from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas.response import SchemaResponse, TableInfo, ColumnInfo
from app.services import schema_service
from app.utils.errors import DatabaseError, InvalidDatabaseError

router = APIRouter()

_DATABASE_NAMES = {
    "university": "University Database",
    "company": "Company Database",
}


def _get_db_path_or_404(database_id: str) -> str:
    db_path = settings.get_db_path(database_id)
    if not db_path:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown database ID: '{database_id}'. Valid options: university, company.",
        )
    return db_path


@router.get(
    "/databases/{database_id}/schema",
    response_model=SchemaResponse,
    tags=["Schema"],
)
async def get_schema(database_id: str):
    """Returns full schema information for the specified database."""
    db_path = _get_db_path_or_404(database_id)
    try:
        raw_tables = schema_service.get_schema(db_path)
    except DatabaseError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to retrieve schema.")

    tables = []
    for t in raw_tables:
        columns = [ColumnInfo(**col) for col in t["columns"]]
        tables.append(TableInfo(name=t["name"], row_count=t["row_count"], columns=columns))

    return SchemaResponse(
        database_id=database_id,
        database_name=_DATABASE_NAMES.get(database_id, database_id),
        tables=tables,
    )


@router.get(
    "/databases/{database_id}/tables",
    tags=["Schema"],
)
async def get_tables(database_id: str):
    """Returns a simple list of table names for the specified database."""
    db_path = _get_db_path_or_404(database_id)
    try:
        tables = schema_service.get_tables(db_path)
    except DatabaseError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to retrieve tables.")
    return {"database_id": database_id, "tables": tables}
