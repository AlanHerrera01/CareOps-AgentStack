"""Repository ports for the synthetic read model."""

from dataclasses import dataclass
from typing import Protocol

from app.domain.incidents.models import (
    Incident,
    IncidentStatus,
    ServiceNode,
    Severity,
)


@dataclass(frozen=True, slots=True)
class IncidentQuery:
    """Filtering criteria for the incident list."""

    severity: Severity | None = None
    status: IncidentStatus | None = None
    search: str | None = None


@dataclass(frozen=True, slots=True)
class IncidentPage:
    """One page of incidents plus the total matching count."""

    items: tuple[Incident, ...]
    total: int
    limit: int
    offset: int


class ServiceCatalogRepository(Protocol):
    """Read-only access to the synthetic service catalog."""

    def list_services(self) -> tuple[ServiceNode, ...]: ...

    def get_service(self, service_id: str) -> ServiceNode | None: ...


class IncidentRepository(Protocol):
    """Read-only access to synthetic incidents and their evidence."""

    def list_incidents(
        self,
        query: IncidentQuery,
        *,
        limit: int,
        offset: int,
    ) -> IncidentPage: ...

    def get_incident(self, incident_id: str) -> Incident | None: ...
