"""Custom exceptions and error sanitization for QueryCraft."""

from fastapi import HTTPException


# ─── Custom Exception Classes ────────────────────────────────────────────────


class QueryCraftError(Exception):
    """Base class for all QueryCraft errors."""


class ValidationError(QueryCraftError):
    """SQL validation failed."""


class ExecutionError(QueryCraftError):
    """SQL execution failed."""


class TimeoutError(QueryCraftError):
    """Query execution exceeded the allowed time limit."""


class DatabaseError(QueryCraftError):
    """Database is unavailable or misconfigured."""


class AIServiceError(QueryCraftError):
    """Gemini API call failed."""


class InvalidDatabaseError(QueryCraftError):
    """Unknown database ID supplied."""


# ─── Error Sanitizer ─────────────────────────────────────────────────────────

# Patterns that should never appear in user-facing messages.
_SENSITIVE_PATTERNS = [
    "data/",
    ".db",
    "sqlite",
    "sqlalchemy",
    "traceback",
    "file:",
    "\\\\",
    "c:/",
    "c:\\",
    "/home/",
    "/var/",
    "gemini_api_key",
    "api_key",
]


def sanitize_error(message: str) -> str:
    """Remove sensitive system details from an error message."""
    lower = message.lower()
    for pattern in _SENSITIVE_PATTERNS:
        if pattern.lower() in lower:
            return "An internal error occurred. Please try again."
    return message


def to_http_error(exc: QueryCraftError) -> HTTPException:
    """Convert a QueryCraftError into an appropriate HTTPException."""
    if isinstance(exc, InvalidDatabaseError):
        return HTTPException(status_code=400, detail=str(exc))
    if isinstance(exc, ValidationError):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, TimeoutError):
        return HTTPException(status_code=408, detail=str(exc))
    if isinstance(exc, AIServiceError):
        return HTTPException(status_code=503, detail=str(exc))
    if isinstance(exc, DatabaseError):
        return HTTPException(status_code=503, detail=str(exc))
    # ExecutionError and fallthrough
    return HTTPException(status_code=500, detail=sanitize_error(str(exc)))
