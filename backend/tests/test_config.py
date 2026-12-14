"""Tests for validated runtime configuration."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_have_development_defaults() -> None:
    settings = Settings(_env_file=None)

    assert settings.environment == "development"
    assert settings.cors_origins == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


def test_settings_parse_cors_origins_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAREOPS_CORS_ORIGINS", '["https://careops.example"]')

    settings = Settings(_env_file=None)

    assert settings.cors_origins == ["https://careops.example"]


def test_settings_reject_invalid_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAREOPS_ENVIRONMENT", "staging")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_have_database_defaults() -> None:
    settings = Settings(_env_file=None)

    assert settings.database_url == "sqlite+pysqlite:///./careops.db"
    assert settings.database_echo is False


def test_settings_parse_database_echo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAREOPS_DATABASE_ECHO", "true")

    settings = Settings(_env_file=None)

    assert settings.database_echo is True


def test_settings_reject_non_sqlite_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAREOPS_DATABASE_URL", "postgresql://careops@localhost/careops")

    with pytest.raises(ValidationError, match="must use SQLite"):
        Settings(_env_file=None)


def test_settings_reject_unparseable_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAREOPS_DATABASE_URL", "not a url")

    with pytest.raises(ValidationError, match="valid SQLAlchemy URL"):
        Settings(_env_file=None)
