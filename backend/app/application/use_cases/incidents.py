"""Read-only incident use cases."""

from dataclasses import dataclass

from app.application.errors import ResourceNotFoundError
from app.application.ports.repositories import (
    IncidentPage,
    IncidentQuery,
    IncidentRepository,
    ServiceCatalogRepository,
)
from app.domain.incidents.models import Incident, ServiceNode


@dataclass(frozen=True, slots=True)
class IncidentDetail:
    """An incident joined with the services it affects."""

    incident: Incident
    affected_services: tuple[ServiceNode, ...]


class ListIncidents:
    """Return a filtered, paginated incident list."""

    def __init__(self, incidents: IncidentRepository) -> None:
        self._incidents = incidents

    def execute(
        self,
        query: IncidentQuery,
        *,
        limit: int,
        offset: int,
    ) -> IncidentPage:
        return self._incidents.list_incidents(query, limit=limit, offset=offset)


class GetIncident:
    """Return one incident with its affected services."""

    def __init__(
        self,
        incidents: IncidentRepository,
        catalog: ServiceCatalogRepository,
    ) -> None:
        self._incidents = incidents
        self._catalog = catalog

    def execute(self, incident_id: str) -> IncidentDetail:
        incident = self._incidents.get_incident(incident_id)
        if incident is None:
            raise ResourceNotFoundError("Incident", incident_id)

        affected: list[ServiceNode] = []
        for service_id in incident.affected_service_ids:
            service = self._catalog.get_service(service_id)
            if service is not None:
                affected.append(service)

        return IncidentDetail(incident=incident, affected_services=tuple(affected))
