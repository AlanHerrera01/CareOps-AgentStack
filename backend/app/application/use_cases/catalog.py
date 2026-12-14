"""Read-only service catalog use cases."""

from app.application.errors import ResourceNotFoundError
from app.application.ports.repositories import ServiceCatalogRepository
from app.domain.incidents.models import ServiceNode


class ListServices:
    """Return the complete synthetic service catalog."""

    def __init__(self, catalog: ServiceCatalogRepository) -> None:
        self._catalog = catalog

    def execute(self) -> tuple[ServiceNode, ...]:
        return self._catalog.list_services()


class GetService:
    """Return one service or fail with a public not-found error."""

    def __init__(self, catalog: ServiceCatalogRepository) -> None:
        self._catalog = catalog

    def execute(self, service_id: str) -> ServiceNode:
        service = self._catalog.get_service(service_id)
        if service is None:
            raise ResourceNotFoundError("Service", service_id)
        return service
