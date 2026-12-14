"""Catalog aggregate that validates the synthetic service graph."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.catalog.entities import Service, ServiceDependency, Workflow
from app.domain.errors import InvariantViolation


@dataclass(frozen=True, slots=True)
class ServiceCatalog:
    """A validated, acyclic view of synthetic services, dependencies and workflows."""

    services: tuple[Service, ...]
    dependencies: tuple[ServiceDependency, ...]
    workflows: tuple[Workflow, ...]

    def __post_init__(self) -> None:
        _require_unique_ids("service", [service.id for service in self.services])
        _require_unique_ids("dependency", [dependency.id for dependency in self.dependencies])
        _require_unique_ids("workflow", [workflow.id for workflow in self.workflows])

        service_ids = {service.id for service in self.services}
        _require_known_endpoints(self.dependencies, service_ids)
        _require_known_workflow_services(self.workflows, service_ids)
        _require_acyclic(self.dependencies, service_ids)

    @property
    def service_ids(self) -> frozenset[UUID]:
        """Return the identifiers of every service in the catalog."""
        return frozenset(service.id for service in self.services)


def _require_unique_ids(kind: str, identifiers: list[UUID]) -> None:
    if len(set(identifiers)) != len(identifiers):
        raise InvariantViolation(
            f"catalog.duplicate_{kind}_id",
            f"Catalog contains duplicate {kind} identifiers.",
        )


def _require_known_endpoints(
    dependencies: tuple[ServiceDependency, ...],
    service_ids: set[UUID],
) -> None:
    for dependency in dependencies:
        if dependency.source_service_id not in service_ids:
            raise InvariantViolation(
                "catalog.unknown_dependency_source",
                "A dependency references an unknown source service.",
            )
        if dependency.target_service_id not in service_ids:
            raise InvariantViolation(
                "catalog.unknown_dependency_target",
                "A dependency references an unknown target service.",
            )


def _require_known_workflow_services(
    workflows: tuple[Workflow, ...],
    service_ids: set[UUID],
) -> None:
    for workflow in workflows:
        if not set(workflow.service_ids).issubset(service_ids):
            raise InvariantViolation(
                "catalog.unknown_workflow_service",
                "A workflow references a service that is not in the catalog.",
            )


def _require_acyclic(
    dependencies: tuple[ServiceDependency, ...],
    service_ids: set[UUID],
) -> None:
    graph: dict[UUID, set[UUID]] = {service_id: set() for service_id in service_ids}
    for dependency in dependencies:
        graph[dependency.source_service_id].add(dependency.target_service_id)

    visiting: set[UUID] = set()
    visited: set[UUID] = set()

    def visit(node: UUID) -> None:
        if node in visiting:
            raise InvariantViolation(
                "catalog.cycle",
                "The service dependency graph must be acyclic.",
            )
        if node in visited:
            return
        visiting.add(node)
        for neighbour in graph[node]:
            visit(neighbour)
        visiting.remove(node)
        visited.add(node)

    for service_id in graph:
        visit(service_id)
