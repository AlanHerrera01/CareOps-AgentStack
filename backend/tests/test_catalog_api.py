"""Service catalog HTTP contract tests."""

from fastapi.testclient import TestClient

_SERVICE_KEYS = {"id", "name", "tier", "criticality", "description", "depends_on"}


def test_list_services_returns_the_seeded_catalog(client: TestClient) -> None:
    response = client.get("/api/v1/services")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 8
    assert [item["id"] for item in body["items"]] == [
        "svc-identity-service",
        "svc-ehr-core",
        "svc-integration-gateway",
        "svc-order-connector",
        "svc-lab-results",
        "svc-pharmacy-verification",
        "svc-audit-log",
        "svc-notifications",
    ]
    assert set(body["items"][0]) == _SERVICE_KEYS
    assert [item["tier"] for item in body["items"]] == sorted(
        item["tier"] for item in body["items"]
    )


def test_get_service_returns_one_service(client: TestClient) -> None:
    response = client.get("/api/v1/services/svc-ehr-core")

    assert response.status_code == 200
    assert response.json() == {
        "id": "svc-ehr-core",
        "name": "Core EHR Platform",
        "tier": 1,
        "criticality": "critical",
        "description": "Longitudinal clinical record used by every care team.",
        "depends_on": [],
    }


def test_get_service_returns_the_not_found_envelope(client: TestClient) -> None:
    response = client.get("/api/v1/services/svc-unknown")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert body["error"]["message"] == "Service 'svc-unknown' was not found."
    assert body["error"]["request_id"] == response.headers["x-request-id"]
    assert "details" not in body["error"]
