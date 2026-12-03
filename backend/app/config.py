"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from typing import Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Gemini AI
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-3.5-flash-lite"

    # Application
    app_env: str = "development"
    debug: bool = True
    app_version: str = "1.0.0"

    # Server
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    # CORS
    frontend_origin: str = "http://localhost:5173"

    # Query limits
    max_query_rows: int = 100
    query_timeout_seconds: int = 5

    # Database paths (relative to backend/ working directory)
    university_db_path: str = "data/university.db"
    company_db_path: str = "data/company.db"

    @property
    def ai_enabled(self) -> bool:
        """True when a Gemini API key is configured."""
        return bool(self.gemini_api_key and self.gemini_api_key.strip())

    @property
    def ai_mode(self) -> str:
        """'gemini' when AI is enabled, 'fallback' otherwise."""
        return "gemini" if self.ai_enabled else "fallback"

    def get_db_path(self, database_id: str) -> Optional[str]:
        """Return the filesystem path for a known database ID."""
        mapping = {
            "university": self.university_db_path,
            "company": self.company_db_path,
        }
        return mapping.get(database_id)

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def _empty_str_to_none(cls, v: Optional[str]) -> Optional[str]:
        if v == "" or v == "your_gemini_api_key_here":
            return None
        return v


# Module-level singleton
settings = Settings()
