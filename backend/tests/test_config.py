"""Configuration validation tests."""

from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings


def test_defaults_are_safe_and_complete() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "CareOps AI"
    assert settings.app_version == "0.1.0"
    assert settings.service_name == "careops-api"
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.llm_provider == "gemini"
    assert settings.gemini_api_key is None
    assert settings.gemini_model == ""
    assert settings.aws_region == "us-east-1"
    assert settings.database_path == "data/careops.db"
    assert settings.cors_origins == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


def test_environment_variables_override_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "CareOps Test")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("APP_DEBUG", "true")
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("CORS_ORIGINS", '["https://careops.example"]')
    monkeypatch.setenv("GEMINI_API_KEY", "not-a-real-key")

    settings = Settings(_env_file=None)

    assert settings.app_name == "CareOps Test"
    assert settings.app_env == "test"
    assert settings.app_debug is True
    assert settings.llm_provider == "fake"
    assert settings.cors_origins == ["https://careops.example"]
    assert isinstance(settings.gemini_api_key, SecretStr)
    assert "not-a-real-key" not in repr(settings)


def test_empty_api_key_becomes_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "   ")

    settings = Settings(_env_file=None)

    assert settings.gemini_api_key is None


@pytest.mark.parametrize(
    "prefix",
    ["api/v1", "/", "/api/v1/"],
)
def test_invalid_api_prefix_is_rejected(prefix: str) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, api_v1_prefix=prefix)


def test_invalid_cors_origin_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, cors_origins=["ftp://careops.example"])


def test_wildcard_cors_origin_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, cors_origins=["*"])


def test_empty_cors_origins_are_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, cors_origins=[])


def test_cors_origin_is_normalized() -> None:
    settings = Settings(_env_file=None, cors_origins=["http://localhost:5173/"])

    assert settings.cors_origins == ["http://localhost:5173"]


def test_invalid_environment_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="staging")


def test_invalid_provider_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, llm_provider="openai")


def test_empty_service_name_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, service_name="   ")


@pytest.mark.parametrize(
    "database_path",
    ["", "   ", ":memory:", "data/careops", "data/careops.txt"],
)
def test_invalid_database_path_is_rejected(database_path: str) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_path=database_path)


def test_database_path_is_configurable_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    database_path = str(tmp_path / "careops-test.sqlite")
    monkeypatch.setenv("DATABASE_PATH", database_path)

    settings = Settings(_env_file=None)

    assert settings.database_path == database_path
