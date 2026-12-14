"""Health endpoint integration tests."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "CareOps AI"
    assert body["version"] == "0.1.0"


def test_openapi_document_lists_health_endpoint() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]


def test_cors_allows_configured_development_origins() -> None:
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"

    loopback_response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://127.0.0.1:5173"},
    )

    assert loopback_response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"


def test_cors_ignores_unknown_origins() -> None:
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://evil.example"},
    )

    assert "access-control-allow-origin" not in response.headers
