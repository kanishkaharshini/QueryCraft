"""Pydantic request models for QueryCraft API."""

from pydantic import BaseModel, Field, field_validator


VALID_DATABASE_IDS = {"university", "company"}


class GenerateQueryRequest(BaseModel):
    database_id: str = Field(..., description="Database identifier: 'university' or 'company'")
    question: str = Field(..., min_length=1, max_length=1000, description="Natural-language question")

    @field_validator("database_id")
    @classmethod
    def validate_database_id(cls, v: str) -> str:
        if v not in VALID_DATABASE_IDS:
            raise ValueError(f"database_id must be one of: {', '.join(sorted(VALID_DATABASE_IDS))}")
        return v

    @field_validator("question")
    @classmethod
    def validate_question(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Question cannot be empty or whitespace.")
        return stripped


class ExecuteQueryRequest(BaseModel):
    database_id: str = Field(..., description="Database identifier: 'university' or 'company'")
    sql: str = Field(..., min_length=1, max_length=5000, description="SQL SELECT query to execute")

    @field_validator("database_id")
    @classmethod
    def validate_database_id(cls, v: str) -> str:
        if v not in VALID_DATABASE_IDS:
            raise ValueError(f"database_id must be one of: {', '.join(sorted(VALID_DATABASE_IDS))}")
        return v

    @field_validator("sql")
    @classmethod
    def validate_sql_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("SQL cannot be empty or whitespace.")
        return stripped
