"""FastAPI application factory for QueryCraft."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import databases, health, queries, schema
from app.config import settings
from app.database.seed import ensure_databases

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize databases on startup."""
    logger.info("QueryCraft backend starting up...")
    logger.info("AI mode: %s", settings.ai_mode)
    if settings.ai_enabled:
        logger.info("Gemini model: %s", settings.gemini_model)
    else:
        logger.info("No GEMINI_API_KEY configured – running in Demo Mode.")

    ensure_databases(settings.university_db_path, settings.company_db_path)
    logger.info("Sample databases ready.")
    yield
    logger.info("QueryCraft backend shutting down.")


def create_app() -> FastAPI:
    app = FastAPI(
        title="QueryCraft API",
        description="Natural Language to SQL Assistant – Backend API",
        version=settings.app_version,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    # Routes – all prefixed with /api
    app.include_router(health.router, prefix="/api")
    app.include_router(databases.router, prefix="/api")
    app.include_router(schema.router, prefix="/api")
    app.include_router(queries.router, prefix="/api")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.debug,
    )
