from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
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

    # Application
    APP_NAME: str = "askiit API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"]
    )

    # Database
    DATABASE_URL: str = Field(
        ...,
        description="Async SQLAlchemy URL (postgresql+asyncpg://...)",
    )
    DB_POOL_SIZE: int = Field(default=10, ge=1, le=50)
    DB_MAX_OVERFLOW: int = Field(default=20, ge=0, le=100)
    DB_POOL_PRE_PING: bool = True

    # Chroma Vector Database
    CHROMA_PERSIST_DIRECTORY: Path = Path("index/chroma")
    CHROMA_COLLECTION_NAME: str = "rag_documents"
    CHROMA_DISTANCE_METRIC: Literal["cosine", "l2", "ip"] = "cosine"

    # Groq LLM
    GROQ_API_KEY: SecretStr = Field(...)

    GROQ_MODEL: str = "qwen/qwen3.8-27b"
    GROQ_TEMPERATURE: float = Field(default=0.6, ge=0.0, le=2.0)
    GROQ_MAX_TOKENS: int = Field(default=512, gt=0)
    GROQ_TIMEOUT: int = Field(default=60, gt=0)
    GROQ_MAX_RETRIES: int = Field(default=2, ge=0)

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache
def get_settings() -> Settings:
    """Create settings once and reuse them across the application."""
    return Settings()


settings = get_settings()