"""Read-only use cases for the synthetic service catalog."""

from collections.abc import Callable
from dataclasses import dataclass
from uuid import UUID

from app.application.errors import ResourceNotFound
from app.application.pagination import (
    DEFAULT_LIMIT,
    Page,
    decode_cursor,
    encode_cursor,
    paginate,
    validate_limit,
)
from app.application.ports.repositories import CatalogRepository
from app.domain.catalog import (
    Service,
    ServiceDependency,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    Workflow,
)

_SERVICE_CURSOR_KEYS = frozenset({"name", "id"})
_WORKFLOW_CURSOR_KEYS = frozenset({"name", "id"})


@dataclass(frozen=True, slots=True)
class ListServicesQuery:
    """Filters and pagination for the service listing."""

    tier: ServiceTier | None = None
    kind: ServiceKind | None = None
    status: ServiceStatus | None = None
    limit: int = DEFAULT_LIMIT
    cursor: str | None = None


@dataclass(frozen=True, slots=True)
class ListWorkflowsQuery:
    """Pagination for the workflow listing."""

    limit: int = DEFAULT_LIMIT
    cursor: str | None = None


@dataclass(frozen=True, slots=True)
class ServiceDetail:
    """A service together with its outgoing and incoming dependencies."""

    service: Service
    dependencies: tuple[ServiceDependency, ...]
    dependents: tuple[ServiceDependency, ...]


class ListServices:
    """List synthetic services with filters and keyset pagination."""

    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def execute(self, query: ListServicesQuery) -> Page[Service]:
        validate_limit(query.limit)
        services = self._repository.list_services(
            tier=query.tier,
            kind=query.kind,
            status=query.status,
        )
        after = _name_after(query.cursor, _SERVICE_CURSOR_KEYS)
        return paginate(
            services,
            limit=query.limit,
            after=None if after is None else lambda service: after(service.name, service.id),
            cursor_for=lambda service: encode_cursor({"name": service.name, "id": str(service.id)}),
        )


class GetService:
    """Return one service with its direct dependencies and dependents."""

    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def execute(self, service_id: UUID) -> ServiceDetail:
        service = self._repository.get_service(service_id)
        if service is None:
            raise ResourceNotFound("The requested service does not exist.")

        dependencies = self._repository.dependencies_for(service_id)
        dependents = tuple(
            dependency
            for dependency in self._repository.list_dependencies()
            if dependency.target_service_id == service_id
        )
        return ServiceDetail(
            service=service,
            dependencies=tuple(dependencies),
            dependents=dependents,
        )


class ListWorkflows:
    """List synthetic workflows with keyset pagination."""

    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def execute(self, query: ListWorkflowsQuery) -> Page[Workflow]:
        validate_limit(query.limit)
        workflows = self._repository.list_workflows()
        after = _name_after(query.cursor, _WORKFLOW_CURSOR_KEYS)
        return paginate(
            workflows,
            limit=query.limit,
            after=None if after is None else lambda workflow: after(workflow.name, workflow.id),
            cursor_for=lambda workflow: encode_cursor(
                {"name": workflow.name, "id": str(workflow.id)}
            ),
        )


def _name_after(cursor: str | None, keys: frozenset[str]) -> Callable[[str, UUID], bool] | None:
    if cursor is None:
        return None
    position = decode_cursor(cursor, keys=keys)
    target = (position["name"], position["id"])
    return lambda name, identifier: (name, str(identifier)) > target
