"""Repository ports defined by the application layer."""

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol
from uuid import UUID

from app.domain.catalog import (
    Service,
    ServiceDependency,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    Workflow,
)
from app.domain.incidents import Incident, IncidentService, IncidentSeverity, IncidentStatus


class CatalogRepository(Protocol):
    """Read access to the synthetic service catalog."""

    def get_service(self, service_id: UUID) -> Service | None:
        """Return one service or ``None`` when it does not exist."""
        ...

    def list_services(
        self,
        *,
        tier: ServiceTier | None = None,
        kind: ServiceKind | None = None,
        status: ServiceStatus | None = None,
    ) -> Sequence[Service]:
        """Return services ordered by name, optionally filtered."""
        ...

    def list_dependencies(self) -> Sequence[ServiceDependency]:
        """Return every dependency edge in the catalog."""
        ...

    def dependencies_for(self, service_id: UUID) -> Sequence[ServiceDependency]:
        """Return the outgoing dependency edges of a service."""
        ...

    def get_workflow(self, workflow_id: UUID) -> Workflow | None:
        """Return one workflow or ``None`` when it does not exist."""
        ...

    def list_workflows(self) -> Sequence[Workflow]:
        """Return every workflow ordered by name."""
        ...


class IncidentRepository(Protocol):
    """Persistence access to synthetic incidents and their affected services."""

    def add(self, incident: Incident) -> None:
        """Stage a new incident for persistence."""
        ...

    def get(self, incident_id: UUID) -> Incident | None:
        """Return one incident or ``None`` when it does not exist."""
        ...

    def list(
        self,
        *,
        status: IncidentStatus | None = None,
        severity: IncidentSeverity | None = None,
        detected_from: datetime | None = None,
        detected_to: datetime | None = None,
    ) -> Sequence[Incident]:
        """Return incidents ordered by detection time, newest first."""
        ...

    def add_affected_service(self, link: IncidentService) -> None:
        """Associate a service with an incident."""
        ...

    def list_affected_services(self, incident_id: UUID) -> Sequence[IncidentService]:
        """Return the services associated with an incident."""
        ...
