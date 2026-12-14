"""Tests for the global exception handler."""

import logging
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def client_with_failing_route() -> Iterator[TestClient]:
    """Build an app with routes that raise unexpected and HTTP errors."""
    app = create_app(Settings(environment="test"))

    @app.get("/api/v1/fail", include_in_schema=False)
    async def fail() -> None:
        raise RuntimeError("sensitive internal detail")

    @app.get("/api/v1/teapot", include_in_schema=False)
    async def teapot() -> None:
        raise HTTPException(status_code=418, detail="Short and stout")

    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


def test_unhandled_exception_returns_safe_envelope(
    client_with_failing_route: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.ERROR, logger="app.presentation.middleware.error_handlers"):
        response = client_with_failing_route.get("/api/v1/fail")

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "internal_error",
            "message": "An unexpected error occurred.",
        }
    }
    assert "sensitive internal detail" not in response.text
    assert any(record.message == "unhandled_exception" for record in caplog.records)


def test_http_exception_returns_safe_envelope(client_with_failing_route: TestClient) -> None:
    response = client_with_failing_route.get("/api/v1/teapot")

    assert response.status_code == 418
    assert response.json() == {
        "error": {
            "code": "http_error",
            "message": "The request was rejected.",
        }
    }
