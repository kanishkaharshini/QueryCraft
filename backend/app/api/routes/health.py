"""Health check endpoint."""

from fastapi import APIRouter

from app.config import settings
from app.schemas.response import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Returns backend health and AI configuration status.

    Does not expose API keys or secrets.
    """
    return HealthResponse(
        status="ok",
        ai_mode=settings.ai_mode,
        model=settings.gemini_model if settings.ai_enabled else None,
        version=settings.app_version,
    )
