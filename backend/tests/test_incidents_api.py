"""Incident HTTP contract tests."""

import pytest
from fastapi.testclient import TestClient

_SUMMARY_KEYS = {
    "id",
    "code",
    "title",
    "summary",
    "severity",
    "status",
    "started_at",
    "detected_at",
    "owner",
    "affected_service_ids",
    "evidence_count",
}


def test_list_incidents_returns_newest_first(client: TestClient) -> None:
    response = client.get("/api/v1/incidents")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert body["limit"] == 20
    assert body["offset"] == 0
    assert [item["code"] for item in body["items"]] == [
        "INC-2026-0001",
        "INC-2026-0002",
        "INC-2026-0003",
        "INC-2026-0004",
    ]
    assert [item["evidence_count"] for item in body["items"]] == [6, 3, 3, 2]
    assert set(body["items"][0]) == _SUMMARY_KEYS
    assert body["items"][0]["severity"] == "critical"
    assert body["items"][0]["status"] == "investigating"
    assert body["items"][0]["started_at"].startswith("2026-02-11T08:12:00")


def test_list_incidents_filters_by_severity(client: TestClient) -> None:
    response = client.get("/api/v1/incidents", params={"severity": "critical"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == "inc-2026-0001"


def test_list_incidents_filters_by_status(client: TestClient) -> None:
    response = client.get("/api/v1/incidents", params={"status": "resolved"})

    assert response.status_code == 200
    body = response.json()
    assert [item["code"] for item in body["items"]] == ["INC-2026-0003", "INC-2026-0004"]


def test_list_incidents_searches_title_and_summary(client: TestClient) -> None:
    response = client.get("/api/v1/incidents", params={"search": "CERTIFICATE"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["code"] == "INC-2026-0001"


def test_list_incidents_paginates(client: TestClient) -> None:
    response = client.get("/api/v1/incidents", params={"limit": 2, "offset": 2})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert body["limit"] == 2
    assert body["offset"] == 2
    assert [item["code"] for item in body["items"]] == ["INC-2026-0003", "INC-2026-0004"]


@pytest.mark.parametrize(
    "params",
    [
        {"severity": "urgent"},
        {"status": "paused"},
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"search": "x" * 81},
    ],
)
def test_list_incidents_rejects_invalid_parameters(
    client: TestClient, params: dict[str, str | int]
) -> None:
    response = client.get("/api/v1/incidents", params=params)

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["details"][0]["location"][0] == "query"


def test_get_incident_returns_services_and_evidence(client: TestClient) -> None:
    response = client.get("/api/v1/incidents/inc-2026-0001")

    assert response.status_code == 200
    body = response.json()
    assert body["code"] == "INC-2026-0001"
    assert body["evidence_count"] == 6
    assert [service["id"] for service in body["affected_services"]] == [
        "svc-integration-gateway",
        "svc-order-connector",
        "svc-pharmacy-verification",
    ]
    assert [item["id"] for item in body["evidence"]] == [
        "ev-2026-0001-01",
        "ev-2026-0001-02",
        "ev-2026-0001-03",
        "ev-2026-0001-04",
        "ev-2026-0001-05",
        "ev-2026-0001-06",
    ]
    assert all(0.0 <= item["confidence"] <= 1.0 for item in body["evidence"])
    assert body["affected_services"][0]["name"] == "Integration Gateway"


def test_get_incident_returns_the_not_found_envelope(client: TestClient) -> None:
    response = client.get("/api/v1/incidents/inc-unknown")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert body["error"]["message"] == "Incident 'inc-unknown' was not found."
    assert body["error"]["request_id"] == response.headers["x-request-id"]
