"""Framework-free incident entities."""

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.domain.errors import InvariantViolation
from app.domain.incidents.enums import (
    AddedBy,
    IncidentImpact,
    IncidentSeverity,
    IncidentStatus,
)
from app.domain.shared.time import require_aware, require_non_empty, utc_now


@dataclass(frozen=True, slots=True)
class Incident:
    """A synthetic disruption that anchors an investigation."""

    id: UUID
    title: str
    description: str
    severity: IncidentSeverity
    reported_by: str
    detected_at: datetime
    started_at: datetime
    status: IncidentStatus = IncidentStatus.OPEN
    resolved_at: datetime | None = None
    synthetic: bool = True
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        require_non_empty(self.title, "incident.title")
        require_non_empty(self.description, "incident.description")
        require_non_empty(self.reported_by, "incident.reported_by")
        require_aware(self.detected_at, "incident.detected_at")
        require_aware(self.started_at, "incident.started_at")
        require_aware(self.created_at, "incident.created_at")
        require_aware(self.updated_at, "incident.updated_at")

        if not self.synthetic:
            raise InvariantViolation(
                "incident.synthetic",
                "Incidents must be synthetic.",
            )
        if self.started_at < self.detected_at:
            raise InvariantViolation(
                "incident.start_before_detection",
                "An incident cannot start before it is detected.",
            )
        if self.resolved_at is not None:
            require_aware(self.resolved_at, "incident.resolved_at")
            if self.status is not IncidentStatus.RESOLVED:
                raise InvariantViolation(
                    "incident.resolved_at_requires_resolved",
                    "resolved_at is only valid when the incident is resolved.",
                )
        elif self.status is IncidentStatus.RESOLVED:
            raise InvariantViolation(
                "incident.resolved_requires_timestamp",
                "A resolved incident requires resolved_at.",
            )


@dataclass(frozen=True, slots=True)
class IncidentService:
    """Association between an incident and an affected service."""

    incident_id: UUID
    service_id: UUID
    impact: IncidentImpact
    added_by: AddedBy
    created_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        require_aware(self.created_at, "incident_service.created_at")
