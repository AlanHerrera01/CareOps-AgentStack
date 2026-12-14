"""Unit tests for incident use cases using an in-memory repository."""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from app.application.errors import InvalidCursor, InvalidRequest, ResourceNotFound
from app.application.pagination import Page, encode_cursor
from app.application.use_cases.incidents import (
    GetIncident,
    IncidentDetail,
    ListIncidents,
    ListIncidentsQuery,
)
from app.domain.incidents import (
    AddedBy,
    Incident,
    IncidentImpact,
    IncidentService,
    IncidentSeverity,
    IncidentStatus,
)

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


class FakeIncidentRepository:
    """In-memory implementation of the incident repository port."""

    def __init__(
        self,
        incidents: Sequence[Incident] = (),
        links: Sequence[IncidentService] = (),
    ) -> None:
        self.incidents = list(incidents)
        self.links = list(links)

    def add(self, incident: Incident) -> None:
        self.incidents.append(incident)

    def get(self, incident_id: UUID) -> Incident | None:
        return next(
            (incident for incident in self.incidents if incident.id == incident_id),
            None,
        )

    def list(
        self,
        *,
        status: IncidentStatus | None = None,
        severity: IncidentSeverity | None = None,
        detected_from: datetime | None = None,
        detected_to: datetime | None = None,
    ) -> Sequence[Incident]:
        incidents = [
            incident
            for incident in self.incidents
            if (status is None or incident.status is status)
            and (severity is None or incident.severity is severity)
            and (detected_from is None or incident.detected_at >= detected_from)
            and (detected_to is None or incident.detected_at <= detected_to)
        ]
        return tuple(
            sorted(
                incidents,
                key=lambda incident: (-incident.detected_at.timestamp(), str(incident.id)),
            )
        )

    def add_affected_service(self, link: IncidentService) -> None:
        self.links.append(link)

    def list_affected_services(self, incident_id: UUID) -> Sequence[IncidentService]:
        return tuple(link for link in self.links if link.incident_id == incident_id)


def _incident(
    incident_id: int,
    detected_at: datetime,
    *,
    severity: IncidentSeverity = IncidentSeverity.SEV2,
    status: IncidentStatus = IncidentStatus.OPEN,
) -> Incident:
    return Incident(
        id=UUID(int=incident_id),
        title="Synthetic incident",
        description="Synthetic incident description.",
        severity=severity,
        status=status,
        reported_by="Synthetic Operator",
        detected_at=detected_at,
        started_at=detected_at,
    )


def _repository() -> FakeIncidentRepository:
    return FakeIncidentRepository(
        incidents=(
            _incident(1, NOW),
            _incident(2, NOW + timedelta(hours=1)),
            _incident(
                3,
                NOW + timedelta(hours=1),
                severity=IncidentSeverity.SEV1,
                status=IncidentStatus.INVESTIGATING,
            ),
        )
    )


def _collect(limit: int) -> list[Incident]:
    repository = _repository()
    collected: list[Incident] = []
    cursor: str | None = None
    while True:
        page = ListIncidents(repository).execute(ListIncidentsQuery(limit=limit, cursor=cursor))
        collected.extend(page.items)
        if page.next_cursor is None:
            return collected
        cursor = page.next_cursor


def test_list_incidents_returns_newest_first_with_id_tiebreak() -> None:
    page = ListIncidents(_repository()).execute(ListIncidentsQuery(limit=100))

    assert [incident.id for incident in page.items] == [
        UUID(int=2),
        UUID(int=3),
        UUID(int=1),
    ]
    assert page.next_cursor is None


def test_list_incidents_returns_empty_page() -> None:
    page = ListIncidents(FakeIncidentRepository()).execute(ListIncidentsQuery())

    assert page == Page(items=())


def test_list_incidents_applies_status_and_severity_filters() -> None:
    repository = _repository()

    open_incidents = ListIncidents(repository).execute(
        ListIncidentsQuery(status=IncidentStatus.OPEN)
    )
    severe = ListIncidents(repository).execute(ListIncidentsQuery(severity=IncidentSeverity.SEV1))
    combined = ListIncidents(repository).execute(
        ListIncidentsQuery(
            status=IncidentStatus.OPEN,
            severity=IncidentSeverity.SEV1,
        )
    )

    assert [incident.id for incident in open_incidents.items] == [UUID(int=2), UUID(int=1)]
    assert [incident.id for incident in severe.items] == [UUID(int=3)]
    assert combined.items == ()


def test_list_incidents_applies_detection_window() -> None:
    repository = _repository()

    recent = ListIncidents(repository).execute(
        ListIncidentsQuery(detected_from=NOW + timedelta(minutes=30))
    )
    early = ListIncidents(repository).execute(
        ListIncidentsQuery(detected_to=NOW + timedelta(minutes=30))
    )

    assert [incident.id for incident in recent.items] == [UUID(int=2), UUID(int=3)]
    assert [incident.id for incident in early.items] == [UUID(int=1)]


@pytest.mark.parametrize("limit", [1, 2])
def test_list_incidents_walks_every_page_without_duplicates(limit: int) -> None:
    incidents = _collect(limit)

    assert len(incidents) == 3
    assert len({incident.id for incident in incidents}) == 3


def test_list_incidents_rejects_invalid_cursor() -> None:
    repository = _repository()

    with pytest.raises(InvalidCursor):
        ListIncidents(repository).execute(
            ListIncidentsQuery(cursor=encode_cursor({"detected_at": NOW.isoformat()}))
        )
    with pytest.raises(InvalidCursor):
        ListIncidents(repository).execute(
            ListIncidentsQuery(cursor=encode_cursor({"detected_at": "not-a-date", "id": "abc"}))
        )
    with pytest.raises(InvalidCursor):
        ListIncidents(repository).execute(
            ListIncidentsQuery(
                cursor=encode_cursor({"detected_at": "2026-01-01T12:00:00", "id": "abc"})
            )
        )


@pytest.mark.parametrize(
    "query",
    [
        ListIncidentsQuery(limit=0),
        ListIncidentsQuery(limit=101),
        ListIncidentsQuery(detected_from=datetime(2026, 1, 1, 12, 0)),  # noqa: DTZ001
        ListIncidentsQuery(detected_to=datetime(2026, 1, 1, 12, 0)),  # noqa: DTZ001
        ListIncidentsQuery(
            detected_from=NOW + timedelta(hours=1),
            detected_to=NOW,
        ),
    ],
)
def test_list_incidents_rejects_invalid_input(query: ListIncidentsQuery) -> None:
    with pytest.raises(InvalidRequest):
        ListIncidents(_repository()).execute(query)


def test_get_incident_returns_affected_services() -> None:
    incident = _incident(1, NOW)
    link = IncidentService(
        incident_id=incident.id,
        service_id=UUID(int=42),
        impact=IncidentImpact.DIRECT,
        added_by=AddedBy.OPERATOR,
    )
    repository = FakeIncidentRepository(incidents=(incident,), links=(link,))

    detail = GetIncident(repository).execute(incident.id)
    empty_detail = GetIncident(FakeIncidentRepository(incidents=(incident,))).execute(incident.id)

    assert detail == IncidentDetail(incident=incident, affected_services=(link,))
    assert empty_detail.affected_services == ()


def test_get_incident_rejects_unknown_identifier() -> None:
    with pytest.raises(ResourceNotFound):
        GetIncident(FakeIncidentRepository()).execute(UUID(int=999))
