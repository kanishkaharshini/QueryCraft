"""Pydantic response models for QueryCraft API."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    ai_mode: str
    model: Optional[str]
    version: str


class DatabaseInfo(BaseModel):
    id: str
    name: str
    table_count: int
    description: str


class ColumnInfo(BaseModel):
    name: str
    type: str
    primary_key: bool
    nullable: bool
    foreign_key: Optional[Dict[str, str]] = None


class TableInfo(BaseModel):
    name: str
    row_count: int
    columns: List[ColumnInfo]


class SchemaResponse(BaseModel):
    database_id: str
    database_name: str
    tables: List[TableInfo]


class GenerateQueryResponse(BaseModel):
    sql: str
    explanation: str
    mode: str = Field(..., description="'ai' or 'fallback'")
    warnings: List[str] = Field(default_factory=list)
    clarification_required: bool = False


class ExecuteQueryResponse(BaseModel):
    columns: List[str]
    rows: List[List[Any]]
    row_count: int
    execution_time_ms: float
    success: bool
    error: Optional[str] = None


class ExamplesResponse(BaseModel):
    database_id: str
    examples: List[str]


class ErrorResponse(BaseModel):
    detail: str
