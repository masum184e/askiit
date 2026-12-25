from functools import lru_cache
from pathlib import Path
from typing import Literal
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

SERVER_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    """Centralized, type-validated application settings loaded from environment / .env."""

    model_config = SettingsConfigDict(
        env_file=SERVER_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application & Runtime
    APP_NAME: str = "askiit API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    CORS_ORIGINS: list[str] = Field(default=["http://localhost:3000"])

    # Database (Async PostgreSQL)
    DATABASE_URL: str = Field(..., description="Async SQLAlchemy URL (postgresql+asyncpg://...)")
    DB_POOL_SIZE: int = Field(default=10, ge=1, le=50)
    DB_MAX_OVERFLOW: int = Field(default=20, ge=0, le=100)
    DB_POOL_PRE_PING: bool = True

    # Tiered LLM & Embeddings
    GROQ_API_KEY: SecretStr = Field(...)

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

settings = Settings()