"""Integration tests for the read-only incident API."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.domain.incidents import (
    AddedBy,
    Incident,
    IncidentImpact,
    IncidentService,
    IncidentSeverity,
    IncidentStatus,
)
from app.infrastructure.catalog.seed import build_synthetic_catalog
from app.infrastructure.repositories.incidents import SqlAlchemyIncidentRepository
from tests.api_context import ApiContext

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def _incident(
    identifier: int,
    detected_at: datetime = NOW,
    *,
    severity: IncidentSeverity = IncidentSeverity.SEV2,
    status: IncidentStatus = IncidentStatus.OPEN,
) -> Incident:
    return Incident(
        id=UUID(int=identifier),
        title=f"Synthetic incident {identifier}",
        description="Synthetic incident description.",
        severity=severity,
        status=status,
        reported_by="Synthetic Operator",
        detected_at=detected_at,
        started_at=detected_at,
    )


def _insert(
    api: ApiContext,
    incident: Incident,
    links: tuple[IncidentService, ...] = (),
) -> None:
    with api.database.session_scope() as session:
        repository = SqlAlchemyIncidentRepository(session)
        repository.add(incident)
        for link in links:
            repository.add_affected_service(link)


def test_list_incidents_returns_empty_page(api: ApiContext) -> None:
    response = api.client.get("/api/v1/incidents")

    assert response.status_code == 200
    assert response.json() == {"items": [], "next_cursor": None}


def test_list_incidents_returns_newest_first(api: ApiContext) -> None:
    first = _incident(1, NOW)
    second = _incident(2, NOW + timedelta(hours=1))
    third = _incident(3, NOW + timedelta(hours=2))
    for incident in (first, third, second):
        _insert(api, incident)

    response = api.client.get("/api/v1/incidents")

    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body["items"]] == [
        str(third.id),
        str(second.id),
        str(first.id),
    ]
    assert body["next_cursor"] is None
    assert set(body["items"][0]) == {
        "id",
        "title",
        "description",
        "severity",
        "status",
        "reported_by",
        "detected_at",
        "started_at",
        "resolved_at",
        "synthetic",
    }


def test_list_incidents_applies_status_and_severity_filters(api: ApiContext) -> None:
    _insert(api, _incident(1, NOW))
    _insert(
        api,
        _incident(
            2,
            NOW + timedelta(hours=1),
            severity=IncidentSeverity.SEV1,
            status=IncidentStatus.INVESTIGATING,
        ),
    )

    investigating = api.client.get("/api/v1/incidents", params={"status": "investigating"})
    severe = api.client.get("/api/v1/incidents", params={"severity": "sev1"})
    mismatched = api.client.get("/api/v1/incidents", params={"status": "open", "severity": "sev1"})

    assert [item["id"] for item in investigating.json()["items"]] == [str(UUID(int=2))]
    assert [item["id"] for item in severe.json()["items"]] == [str(UUID(int=2))]
    assert mismatched.json()["items"] == []


def test_list_incidents_applies_detection_window(api: ApiContext) -> None:
    _insert(api, _incident(1, NOW))
    _insert(api, _incident(2, NOW + timedelta(hours=1)))
    _insert(api, _incident(3, NOW + timedelta(hours=2)))

    from_middle = api.client.get(
        "/api/v1/incidents",
        params={"from": (NOW + timedelta(hours=1)).isoformat()},
    )
    to_middle = api.client.get(
        "/api/v1/incidents",
        params={"to": (NOW + timedelta(hours=1)).isoformat()},
    )

    assert [item["id"] for item in from_middle.json()["items"]] == [
        str(UUID(int=3)),
        str(UUID(int=2)),
    ]
    assert [item["id"] for item in to_middle.json()["items"]] == [
        str(UUID(int=2)),
        str(UUID(int=1)),
    ]


def test_list_incidents_supports_cursor_pagination(api: ApiContext) -> None:
    for identifier in (1, 2, 3):
        _insert(api, _incident(identifier, NOW + timedelta(hours=identifier)))

    collected: list[dict[str, object]] = []
    cursor: str | None = None
    while True:
        params: dict[str, str | int] = {"limit": 1}
        if cursor is not None:
            params["cursor"] = cursor
        response = api.client.get("/api/v1/incidents", params=params)
        assert response.status_code == 200
        body = response.json()
        collected.extend(body["items"])
        cursor = body["next_cursor"]
        if cursor is None:
            break

    assert len(collected) == 3
    assert len({str(item["id"]) for item in collected}) == 3


def test_list_incidents_rejects_invalid_cursor(api: ApiContext) -> None:
    response = api.client.get("/api/v1/incidents", params={"cursor": "not-a-cursor"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


def test_list_incidents_rejects_naive_datetime(api: ApiContext) -> None:
    response = api.client.get("/api/v1/incidents", params={"from": "2026-01-01T12:00:00"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


def test_list_incidents_rejects_reversed_window(api: ApiContext) -> None:
    response = api.client.get(
        "/api/v1/incidents",
        params={
            "from": (NOW + timedelta(hours=1)).isoformat(),
            "to": NOW.isoformat(),
        },
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


def test_list_incidents_rejects_unknown_enum(api: ApiContext) -> None:
    response = api.client.get("/api/v1/incidents", params={"severity": "sev9"})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_get_incident_returns_affected_services(api: ApiContext) -> None:
    incident = _incident(1)
    service = build_synthetic_catalog().services[0]
    link = IncidentService(
        incident_id=incident.id,
        service_id=service.id,
        impact=IncidentImpact.DIRECT,
        added_by=AddedBy.OPERATOR,
    )
    _insert(api, incident, (link,))

    response = api.client.get(f"/api/v1/incidents/{incident.id}")

    assert response.status_code == 200
    body = response.json()
    assert body["incident"]["id"] == str(incident.id)
    assert len(body["affected_services"]) == 1
    affected = body["affected_services"][0]
    assert affected["incident_id"] == str(incident.id)
    assert affected["service_id"] == str(service.id)
    assert affected["impact"] == "direct"
    assert affected["added_by"] == "operator"


def test_get_incident_returns_not_found_envelope(api: ApiContext) -> None:
    response = api.client.get("/api/v1/incidents/00000000-0000-0000-0000-0000000003e7")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "The requested incident does not exist.",
        }
    }
