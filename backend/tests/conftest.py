"""Shared pytest fixtures."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import create_app

_APP_ENV_VARS = (
    "APP_NAME",
    "APP_VERSION",
    "APP_ENV",
    "APP_DEBUG",
    "SERVICE_NAME",
    "API_V1_PREFIX",
    "CORS_ORIGINS",
    "LOG_LEVEL",
    "DATABASE_PATH",
    "LLM_PROVIDER",
    "GEMINI_API_KEY",
    "GEMINI_MODEL",
    "AWS_REGION",
    "BEDROCK_MODEL_ID",
)


@pytest.fixture(autouse=True)
def _isolate_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Prevent developer shell variables from affecting configuration tests."""
    for name in _APP_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> Iterator[None]:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    """Settings isolated from the developer's `.env` file."""
    return Settings(
        _env_file=None,
        app_env="test",
        app_debug=False,
        log_level="WARNING",
        database_path=str(tmp_path / "careops-test.db"),
        cors_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    )


@pytest.fixture
def client(test_settings: Settings) -> Iterator[TestClient]:
    """HTTP client bound to a freshly built application."""
    application = create_app(test_settings)
    with TestClient(application, raise_server_exceptions=False) as test_client:
        yield test_client
