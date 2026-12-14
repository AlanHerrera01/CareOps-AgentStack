"""Read-only use cases for synthetic incidents."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from app.application.errors import InvalidCursor, InvalidRequest, ResourceNotFound
from app.application.pagination import (
    DEFAULT_LIMIT,
    Page,
    decode_cursor,
    encode_cursor,
    paginate,
    validate_limit,
)
from app.application.ports.repositories import IncidentRepository
from app.domain.incidents import Incident, IncidentService, IncidentSeverity, IncidentStatus

_INCIDENT_CURSOR_KEYS = frozenset({"detected_at", "id"})


@dataclass(frozen=True, slots=True)
class ListIncidentsQuery:
    """Filters and pagination for the incident listing."""

    status: IncidentStatus | None = None
    severity: IncidentSeverity | None = None
    detected_from: datetime | None = None
    detected_to: datetime | None = None
    limit: int = DEFAULT_LIMIT
    cursor: str | None = None


@dataclass(frozen=True, slots=True)
class IncidentDetail:
    """An incident together with its affected services."""

    incident: Incident
    affected_services: tuple[IncidentService, ...]


class ListIncidents:
    """List synthetic incidents with filters and keyset pagination."""

    def __init__(self, repository: IncidentRepository) -> None:
        self._repository = repository

    def execute(self, query: ListIncidentsQuery) -> Page[Incident]:
        validate_limit(query.limit)
        _validate_window(query.detected_from, query.detected_to)
        incidents = self._repository.list(
            status=query.status,
            severity=query.severity,
            detected_from=query.detected_from,
            detected_to=query.detected_to,
        )
        after = _detected_after(query.cursor)
        return paginate(
            incidents,
            limit=query.limit,
            after=after,
            cursor_for=lambda incident: encode_cursor(
                {
                    "detected_at": incident.detected_at.astimezone(UTC).isoformat(),
                    "id": str(incident.id),
                }
            ),
        )


class GetIncident:
    """Return one incident with its affected services."""

    def __init__(self, repository: IncidentRepository) -> None:
        self._repository = repository

    def execute(self, incident_id: UUID) -> IncidentDetail:
        incident = self._repository.get(incident_id)
        if incident is None:
            raise ResourceNotFound("The requested incident does not exist.")
        return IncidentDetail(
            incident=incident,
            affected_services=tuple(self._repository.list_affected_services(incident_id)),
        )


def _validate_window(
    detected_from: datetime | None,
    detected_to: datetime | None,
) -> None:
    for name, value in (("from", detected_from), ("to", detected_to)):
        if value is not None and value.tzinfo is None:
            raise InvalidRequest(f"Query parameter '{name}' must include a timezone.")
    if detected_from is not None and detected_to is not None and detected_from > detected_to:
        raise InvalidRequest("Query parameter 'from' must not be after 'to'.")


def _detected_after(cursor: str | None) -> Callable[[Incident], bool] | None:
    if cursor is None:
        return None
    position = decode_cursor(cursor, keys=_INCIDENT_CURSOR_KEYS)
    try:
        detected_at = datetime.fromisoformat(position["detected_at"])
    except ValueError as exc:
        raise InvalidCursor("The pagination cursor is invalid.") from exc
    if detected_at.tzinfo is None:
        raise InvalidCursor("The pagination cursor is invalid.")
    incident_id = position["id"]

    def after(incident: Incident) -> bool:
        if incident.detected_at > detected_at:
            return False
        if incident.detected_at < detected_at:
            return True
        return str(incident.id) > incident_id

    return after
