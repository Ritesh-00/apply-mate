from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AliasChoices, Field, SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolves to .../ApplyMate/server regardless of current working directory
SERVER_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Centralized, validated application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=SERVER_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # Application
    APP_NAME: str = "ApplyMate"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"
    DEBUG: bool = False
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = Field(default_factory=lambda: ["http://localhost:3000", "http://localhost:5173"])

    # Paths (anchored to SERVER_DIR to prevent CWD-dependent bugs)
    BASE_DIR: Path = SERVER_DIR

    @computed_field  # type: ignore[prop-decorator]
    @property
    def STORAGE_DIR(self) -> Path:
        return self.BASE_DIR / "storage"

    @computed_field  # type: ignore[prop-decorator]
    @property
    def CHROMA_PERSIST_DIR(self) -> Path:
        return self.STORAGE_DIR / "chroma_db"

    @computed_field  # type: ignore[prop-decorator]
    @property
    def UPLOAD_DIR(self) -> Path:
        return self.STORAGE_DIR / "uploads"

    # MongoDB (accepts either MONGO_URI or MONGODB_URI; SecretStr masks credentials in logs)
    MONGO_URI: SecretStr = Field(validation_alias=AliasChoices("MONGO_URI", "MONGODB_URI"))
    MONGO_DB_NAME: str = "applymate"

    # AI / Search API Keys (SecretStr prevents accidental leakage in logs/tracebacks)
    GOOGLE_API_KEY: SecretStr
    TAVILY_API_KEY: SecretStr
    GROQ_API_KEY: SecretStr | None = None
    OPENAI_API_KEY: SecretStr | None = None

    # LLM & Embedding Configuration
    GEMINI_LLM_MODEL: str = "gemini-2.5-flash-lite"
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIM: int = 768
    LLM_TEMPERATURE: float = 0.2
    LLM_MAX_OUTPUT_TOKENS: int = 2048

    # SMTP Email Outreach (optional until sending is enabled)
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: SecretStr | None = None
    SMTP_FROM_EMAIL: str | None = None
    SMTP_USE_TLS: bool = True

    # JWT Authentication
    JWT_SECRET_KEY: SecretStr = Field(default=SecretStr("dev-only-secret-change-in-production-32bytes"))
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    def ensure_storage_dirs(self) -> None:
        """Create local storage directories if they do not exist."""
        self.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance (validated once at startup)."""
    return Settings()
