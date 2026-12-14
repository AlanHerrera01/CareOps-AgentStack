"""SQLAlchemy implementation of the incident repository port."""

from collections.abc import Sequence
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.incidents import (
    AddedBy,
    Incident,
    IncidentImpact,
    IncidentService,
    IncidentSeverity,
    IncidentStatus,
)
from app.infrastructure.database.models import IncidentRow, IncidentServiceRow


class SqlAlchemyIncidentRepository:
    """Incident persistence backed by SQLite."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, incident: Incident) -> None:
        self._session.add(_to_incident_row(incident))

    def get(self, incident_id: UUID) -> Incident | None:
        row = self._session.get(IncidentRow, str(incident_id))
        return None if row is None else _to_incident(row)

    def list(
        self,
        *,
        status: IncidentStatus | None = None,
        severity: IncidentSeverity | None = None,
        detected_from: datetime | None = None,
        detected_to: datetime | None = None,
    ) -> Sequence[Incident]:
        statement = select(IncidentRow).order_by(
            IncidentRow.detected_at.desc(),
            IncidentRow.id,
        )
        if status is not None:
            statement = statement.where(IncidentRow.status == status.value)
        if severity is not None:
            statement = statement.where(IncidentRow.severity == severity.value)
        if detected_from is not None:
            statement = statement.where(IncidentRow.detected_at >= detected_from)
        if detected_to is not None:
            statement = statement.where(IncidentRow.detected_at <= detected_to)
        return tuple(_to_incident(row) for row in self._session.scalars(statement))

    def add_affected_service(self, link: IncidentService) -> None:
        self._session.add(
            IncidentServiceRow(
                incident_id=str(link.incident_id),
                service_id=str(link.service_id),
                impact=link.impact.value,
                added_by=link.added_by.value,
                created_at=link.created_at,
            )
        )

    def list_affected_services(self, incident_id: UUID) -> Sequence[IncidentService]:
        statement = (
            select(IncidentServiceRow)
            .where(IncidentServiceRow.incident_id == str(incident_id))
            .order_by(IncidentServiceRow.service_id)
        )
        return tuple(_to_incident_service(row) for row in self._session.scalars(statement))


def _to_incident_row(incident: Incident) -> IncidentRow:
    return IncidentRow(
        id=str(incident.id),
        title=incident.title,
        description=incident.description,
        severity=incident.severity.value,
        status=incident.status.value,
        reported_by=incident.reported_by,
        detected_at=incident.detected_at,
        started_at=incident.started_at,
        resolved_at=incident.resolved_at,
        synthetic=incident.synthetic,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
    )


def _to_incident(row: IncidentRow) -> Incident:
    return Incident(
        id=UUID(row.id),
        title=row.title,
        description=row.description,
        severity=IncidentSeverity(row.severity),
        status=IncidentStatus(row.status),
        reported_by=row.reported_by,
        detected_at=row.detected_at,
        started_at=row.started_at,
        resolved_at=row.resolved_at,
        synthetic=row.synthetic,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_incident_service(row: IncidentServiceRow) -> IncidentService:
    return IncidentService(
        incident_id=UUID(row.incident_id),
        service_id=UUID(row.service_id),
        impact=IncidentImpact(row.impact),
        added_by=AddedBy(row.added_by),
        created_at=row.created_at,
    )
