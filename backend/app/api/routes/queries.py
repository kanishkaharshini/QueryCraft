"""Query generation and execution endpoints."""

import logging

from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas.request import ExecuteQueryRequest, GenerateQueryRequest
from app.schemas.response import (
    ExecuteQueryResponse,
    ExamplesResponse,
    GenerateQueryResponse,
)
from app.services import explanation_service, query_executor, schema_service, sql_generator
from app.services.sql_validator import validate_sql
from app.utils.errors import (
    DatabaseError,
    ExecutionError,
    TimeoutError,
    ValidationError,
    to_http_error,
)

logger = logging.getLogger(__name__)
router = APIRouter()

_EXAMPLES = {
    "university": [
        "Show all students.",
        "Find students older than 20.",
        "Count students in each department.",
        "List students enrolled in Computer Science courses.",
        "Find the top 5 students by marks.",
        "Show the number of students in each course.",
        "List all professors and their departments.",
        "Show all courses with their credits.",
        "Find students with a CGPA above 3.5.",
        "List all departments.",
    ],
    "company": [
        "Show all employees.",
        "Find employees earning more than 50000.",
        "List employees in the Engineering department.",
        "Find the highest-paid employees.",
        "Count employees in each department.",
        "Show employees working on more than two projects.",
        "List all projects and their budgets.",
        "Show active projects.",
        "Find employees who joined after 2020.",
        "List all departments and their locations.",
    ],
}


def _get_db_path_or_400(database_id: str) -> str:
    db_path = settings.get_db_path(database_id)
    if not db_path:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown database ID '{database_id}'. Valid options: university, company.",
        )
    return db_path


@router.post(
    "/query/generate",
    response_model=GenerateQueryResponse,
    tags=["Queries"],
)
async def generate_query(body: GenerateQueryRequest):
    """
    Converts a natural-language question into a validated SQL query.

    Uses Google Gemini AI when configured; falls back to rule-based templates otherwise.
    """
    db_path = _get_db_path_or_400(body.database_id)

    try:
        result = sql_generator.generate(
            question=body.question,
            database_id=body.database_id,
            db_path=db_path,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except DatabaseError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        logger.error("Generation error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Query generation failed. Please try again.")

    return GenerateQueryResponse(
        sql=result.get("sql", ""),
        explanation=result.get("explanation", ""),
        mode=result.get("mode", "fallback"),
        warnings=result.get("warnings", []),
        clarification_required=result.get("clarification_required", False),
    )


@router.post(
    "/query/execute",
    response_model=ExecuteQueryResponse,
    tags=["Queries"],
)
async def execute_query(body: ExecuteQueryRequest):
    """
    Validates and executes a SQL SELECT query against the selected database.

    Returns actual rows from the SQLite database.
    """
    db_path = _get_db_path_or_400(body.database_id)

    # Load known tables for validation
    try:
        tables = schema_service.get_tables(db_path)
        known_tables = set(t.lower() for t in tables)
    except Exception:
        known_tables = None

    # Validate SQL before execution
    try:
        validated_sql = validate_sql(body.sql, known_tables, settings.max_query_rows)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    # Execute
    try:
        result = query_executor.execute_query(
            sql=validated_sql,
            db_path=db_path,
            max_rows=settings.max_query_rows,
            timeout_seconds=settings.query_timeout_seconds,
        )
    except TimeoutError as exc:
        raise HTTPException(status_code=408, detail=str(exc))
    except (ExecutionError, DatabaseError) as exc:
        raise to_http_error(exc)
    except Exception as exc:
        logger.error("Execution error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Query execution failed.")

    return ExecuteQueryResponse(**result)


@router.get(
    "/query/examples/{database_id}",
    response_model=ExamplesResponse,
    tags=["Queries"],
)
async def get_examples(database_id: str):
    """Returns example natural-language questions for the selected database."""
    if database_id not in _EXAMPLES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown database ID '{database_id}'.",
        )
    return ExamplesResponse(database_id=database_id, examples=_EXAMPLES[database_id])
