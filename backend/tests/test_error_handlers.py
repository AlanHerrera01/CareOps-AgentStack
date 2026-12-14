"""Global exception handler tests against isolated applications."""

from collections.abc import Iterator

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.application.errors import LLMProviderConfigurationError
from app.presentation.middleware.error_handlers import register_exception_handlers


@pytest.fixture
def error_app() -> Iterator[TestClient]:
    application = FastAPI()
    register_exception_handlers(application)

    @application.get("/validated")
    async def validated(limit: int) -> dict[str, int]:
        return {"limit": limit}

    @application.get("/expected")
    async def expected() -> dict[str, str]:
        raise LLMProviderConfigurationError("GEMINI_API_KEY is required.")

    @application.get("/unexpected")
    async def unexpected() -> dict[str, str]:
        raise RuntimeError("database password is not-a-real-password")

    @application.get("/server-error")
    async def server_error() -> dict[str, str]:
        raise HTTPException(status_code=500, detail="private internals")

    with TestClient(application, raise_server_exceptions=False) as client:
        yield client


def test_validation_error_returns_safe_details(error_app: TestClient) -> None:
    response = error_app.get("/validated?limit=not-an-integer")

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["details"][0]["location"] == ["query", "limit"]
    assert "not-an-integer" not in response.text


def test_application_error_returns_stable_code(error_app: TestClient) -> None:
    response = error_app.get("/expected")

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "llm_provider_configuration_error"
    assert response.json()["error"]["message"] == "GEMINI_API_KEY is required."


def test_unexpected_error_hides_internals(error_app: TestClient) -> None:
    response = error_app.get("/unexpected")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "not-a-real-password" not in response.text
    assert "RuntimeError" not in response.text


def test_server_http_error_hides_detail(error_app: TestClient) -> None:
    response = error_app.get("/server-error")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "http_error"
    assert response.json()["error"]["message"] == "The request could not be completed."
    assert "private internals" not in response.text
