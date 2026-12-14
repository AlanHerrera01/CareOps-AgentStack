"""Integration tests for the read-only catalog API."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.domain.catalog import Service
from app.infrastructure.catalog.seed import build_synthetic_catalog
from app.main import create_app
from tests.api_context import ApiContext


def _catalog_service(name: str) -> Service:
    return next(service for service in build_synthetic_catalog().services if service.name == name)


def test_list_services_returns_seeded_catalog(api: ApiContext) -> None:
    response = api.client.get("/api/v1/catalog/services")

    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 9
    assert body["next_cursor"] is None
    assert set(body["items"][0]) == {
        "id",
        "name",
        "kind",
        "tier",
        "status",
        "owner_team",
        "synthetic",
    }
    assert all(item["synthetic"] is True for item in body["items"])


def test_list_services_applies_filters(api: ApiContext) -> None:
    critical = api.client.get("/api/v1/catalog/services", params={"tier": "critical"})
    ehr = api.client.get("/api/v1/catalog/services", params={"kind": "ehr"})
    unavailable = api.client.get("/api/v1/catalog/services", params={"status": "major_outage"})

    assert len(critical.json()["items"]) == 6
    assert [item["name"] for item in ehr.json()["items"]] == ["Synthetic EHR API"]
    assert unavailable.json()["items"] == []


def test_list_services_supports_cursor_pagination(api: ApiContext) -> None:
    collected: list[dict[str, object]] = []
    cursor: str | None = None

    while True:
        params: dict[str, str | int] = {"limit": 2}
        if cursor is not None:
            params["cursor"] = cursor
        response = api.client.get("/api/v1/catalog/services", params=params)
        assert response.status_code == 200
        body = response.json()
        collected.extend(body["items"])
        cursor = body["next_cursor"]
        if cursor is None:
            break

    assert len(collected) == 9
    assert len({str(item["id"]) for item in collected}) == 9


def test_list_services_rejects_invalid_cursor(api: ApiContext) -> None:
    response = api.client.get("/api/v1/catalog/services", params={"cursor": "not-a-cursor"})

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "invalid_request",
            "message": "The pagination cursor is invalid.",
        }
    }


def test_list_services_rejects_invalid_limit_with_public_envelope(
    api: ApiContext,
) -> None:
    response = api.client.get("/api/v1/catalog/services", params={"limit": 0})

    assert response.status_code == 422
    assert response.json() == {
        "error": {"code": "validation_error", "message": "The request is invalid."}
    }


def test_get_service_returns_dependency_context(api: ApiContext) -> None:
    ehr = _catalog_service("Synthetic EHR API")
    core = _catalog_service("Synthetic Core Database")

    ehr_response = api.client.get(f"/api/v1/catalog/services/{ehr.id}")
    core_response = api.client.get(f"/api/v1/catalog/services/{core.id}")

    assert ehr_response.status_code == 200
    ehr_body = ehr_response.json()
    assert ehr_body["service"]["id"] == str(ehr.id)
    assert len(ehr_body["dependencies"]) == 3
    assert ehr_body["dependents"] == []

    assert core_response.status_code == 200
    core_body = core_response.json()
    assert core_body["dependencies"] == []
    assert len(core_body["dependents"]) == 3
    assert all(item["target_service_id"] == str(core.id) for item in core_body["dependents"])


def test_get_service_returns_not_found_envelope(api: ApiContext) -> None:
    response = api.client.get("/api/v1/catalog/services/00000000-0000-0000-0000-0000000003e7")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "The requested service does not exist.",
        }
    }


def test_get_service_rejects_malformed_identifier(api: ApiContext) -> None:
    response = api.client.get("/api/v1/catalog/services/not-a-uuid")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_list_workflows_returns_required_services(api: ApiContext) -> None:
    response = api.client.get("/api/v1/catalog/workflows")

    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 5
    assert body["next_cursor"] is None
    assert all(item["service_ids"] for item in body["items"])
    assert set(body["items"][0]) == {
        "id",
        "name",
        "category",
        "criticality",
        "service_ids",
    }


def test_list_workflows_supports_cursor_pagination(api: ApiContext) -> None:
    first = api.client.get("/api/v1/catalog/workflows", params={"limit": 2})
    cursor = first.json()["next_cursor"]
    second = api.client.get("/api/v1/catalog/workflows", params={"limit": 2, "cursor": cursor})

    assert first.status_code == 200
    assert cursor is not None
    assert len(first.json()["items"]) == 2
    assert second.status_code == 200
    assert len(second.json()["items"]) == 2


def test_unknown_route_returns_public_envelope(api: ApiContext) -> None:
    response = api.client.get("/api/v1/unknown")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "The requested resource does not exist.",
        }
    }


def test_disallowed_method_returns_public_envelope(api: ApiContext) -> None:
    response = api.client.post("/api/v1/catalog/services")

    assert response.status_code == 405
    assert response.json() == {
        "error": {
            "code": "invalid_request",
            "message": "The HTTP method is not allowed.",
        }
    }


def test_openapi_document_lists_read_only_endpoints(api: ApiContext) -> None:
    response = api.client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/catalog/services" in paths
    assert "/api/v1/catalog/services/{service_id}" in paths
    assert "/api/v1/catalog/workflows" in paths
    assert "/api/v1/incidents" in paths
    assert "/api/v1/incidents/{incident_id}" in paths


def test_catalog_reports_unavailable_database(database_settings: Settings) -> None:
    app = create_app(database_settings)

    with TestClient(app) as client:
        response = client.get("/api/v1/catalog/services")

    assert response.status_code == 503
    assert response.json() == {
        "error": {
            "code": "unavailable",
            "message": "The database is not available.",
        }
    }
