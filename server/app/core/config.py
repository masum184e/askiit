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
    APP_VERSION: str = "2.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    CORS_ORIGINS: list[str] = Field(default=["http://localhost:3000"])

    # Database (Async PostgreSQL)
    DATABASE_URL: str = Field(..., description="Async SQLAlchemy URL (postgresql+asyncpg://...)")
    DB_POOL_SIZE: int = Field(default=10, ge=1, le=50)
    DB_MAX_OVERFLOW: int = Field(default=20, ge=0, le=100)

    # Security & Auth
    JWT_SECRET_KEY: SecretStr = Field(..., min_length=32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=1440, ge=5)

    # Tiered LLM & Embeddings (Planner vs. Fast Grader)
    GEMINI_API_KEY: SecretStr = Field(...)
    PLANNER_LLM_MODEL: str = "gemini-2.5-pro"
    GRADER_LLM_MODEL: str = "gemini-2.5-flash"
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    LLM_TEMPERATURE: float = Field(default=0.2, ge=0.0, le=1.0)

    # LangGraph Agent Guardrails & Memory
    MAX_AGENT_ITERATIONS: int = Field(default=5, ge=1, le=15)
    TOOL_OUTPUT_MAX_ITEMS: int = Field(default=15, ge=1, le=50)
    TOOL_OUTPUT_MAX_CHARS: int = Field(default=6000, ge=500, le=32000)
    CHECKPOINT_DB_URI: str | None = Field(
        default=None,
        description="Optional Postgres/SQLite URI for LangGraph thread persistence",
    )

    # Corrective RAG (CRAG) & Paths
    FAISS_INDEX_DIR: Path = SERVER_ROOT / "app" / "agent" / "rag" / "static" / "faiss_index"
    SYLLABUS_PDF_DIR: Path = SERVER_ROOT / "app" / "agent" / "rag" / "static" / "pdfs"
    SKILLS_DIR: Path = SERVER_ROOT.parent / ".agents" / "skills"
    RAG_TOP_K: int = Field(default=4, ge=1, le=15)

    # External APIs
    CODEFORCES_API_BASE: str = "https://codeforces.com/api"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance so .env is parsed once per process."""
    return Settings()


settings = get_settings()