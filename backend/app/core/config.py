"""Validated runtime configuration for CareOps AI."""

from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
AppEnvironment = Literal["development", "test", "production"]
LLMProviderName = Literal["gemini", "bedrock", "fake"]


class Settings(BaseSettings):
    """Environment-driven settings.

    No phase calls any model yet. The provider fields are validated here so a
    later integration can construct an adapter without changing business logic.
    """

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "CareOps AI"
    app_version: str = "0.1.0"
    app_env: AppEnvironment = "development"
    app_debug: bool = False
    service_name: str = "careops-api"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )
    log_level: LogLevel = "INFO"
    database_path: str = "data/careops.db"

    llm_provider: LLMProviderName = "gemini"
    gemini_api_key: SecretStr | None = None
    gemini_model: str = ""
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "us.amazon.nova-2-lite-v1:0"

    @field_validator("api_v1_prefix")
    @classmethod
    def _validate_api_prefix(cls, value: str) -> str:
        if not value.startswith("/") or value == "/" or value.endswith("/"):
            raise ValueError("api_v1_prefix must start with '/' and have no trailing slash.")
        return value

    @field_validator("cors_origins")
    @classmethod
    def _validate_cors_origins(cls, origins: list[str]) -> list[str]:
        if not origins:
            raise ValueError("At least one CORS origin is required.")
        normalized: list[str] = []
        for origin in origins:
            if origin == "*":
                raise ValueError("Wildcard CORS origins are not allowed.")
            parsed = urlparse(origin)
            if (
                parsed.scheme not in {"http", "https"}
                or not parsed.netloc
                or parsed.path not in {"", "/"}
                or parsed.params
                or parsed.query
                or parsed.fragment
            ):
                raise ValueError(f"Invalid CORS origin: {origin}")
            normalized.append(f"{parsed.scheme}://{parsed.netloc}")
        return normalized

    @field_validator("service_name")
    @classmethod
    def _validate_service_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("service_name must not be empty.")
        return value.strip()

    @field_validator("database_path")
    @classmethod
    def _validate_database_path(cls, value: str) -> str:
        path = value.strip()
        if not path:
            raise ValueError("database_path must not be empty.")
        if path == ":memory:":
            raise ValueError("database_path must be a file path, not an in-memory database.")
        if Path(path).suffix.lower() not in {".db", ".sqlite", ".sqlite3"}:
            raise ValueError("database_path must end in .db, .sqlite or .sqlite3.")
        return path

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def _empty_key_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("gemini_model", "aws_region", "bedrock_model_id")
    @classmethod
    def _strip_text(cls, value: str) -> str:
        return value.strip()


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
