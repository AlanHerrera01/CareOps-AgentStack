"""Health endpoint contract and HTTP middleware tests."""

import re

from fastapi.testclient import TestClient

_REQUEST_ID_PATTERN = re.compile(r"^[a-f0-9]{32}$")


def test_health_endpoint_returns_exact_contract(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {
        "status": "healthy",
        "service": "careops-api",
        "version": "0.1.0",
    }


def test_health_generates_request_id(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    request_id = response.headers["x-request-id"]
    assert _REQUEST_ID_PATTERN.fullmatch(request_id)


def test_health_echoes_valid_request_id(client: TestClient) -> None:
    response = client.get(
        "/api/v1/health",
        headers={"X-Request-ID": "demo.request-123"},
    )

    assert response.headers["x-request-id"] == "demo.request-123"


def test_health_replaces_invalid_request_id(client: TestClient) -> None:
    response = client.get(
        "/api/v1/health",
        headers={"X-Request-ID": "invalid id with spaces"},
    )

    request_id = response.headers["x-request-id"]
    assert request_id != "invalid id with spaces"
    assert _REQUEST_ID_PATTERN.fullmatch(request_id)


def test_openapi_lists_health_endpoint(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    document = response.json()
    assert "/api/v1/health" in document["paths"]
    assert document["info"]["version"] == "0.1.0"
    assert document["info"]["title"] == "CareOps AI API"


def test_cors_allows_configured_origin(client: TestClient) -> None:
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert response.headers["access-control-expose-headers"] == "X-Request-ID"


def test_cors_rejects_unknown_origin(client: TestClient) -> None:
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://evil.example"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_not_found_returns_error_envelope(client: TestClient) -> None:
    response = client.get("/api/v1/unknown")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert body["error"]["message"] == "Not Found"
    assert body["error"]["request_id"] == response.headers["x-request-id"]


def test_method_not_allowed_returns_error_envelope(client: TestClient) -> None:
    response = client.post("/api/v1/health")

    assert response.status_code == 405
    body = response.json()
    assert body["error"]["code"] == "method_not_allowed"
    assert response.headers["allow"] == "GET"
