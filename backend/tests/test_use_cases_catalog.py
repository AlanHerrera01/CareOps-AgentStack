"""Unit tests for catalog use cases using an in-memory repository."""

from collections.abc import Sequence
from uuid import UUID

import pytest

from app.application.errors import InvalidCursor, InvalidRequest, ResourceNotFound
from app.application.pagination import encode_cursor
from app.application.use_cases.catalog import (
    GetService,
    ListServices,
    ListServicesQuery,
    ListWorkflows,
    ListWorkflowsQuery,
)
from app.domain.catalog import (
    Service,
    ServiceCatalog,
    ServiceDependency,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    Workflow,
)
from app.infrastructure.catalog.seed import build_synthetic_catalog


class FakeCatalogRepository:
    """In-memory implementation of the catalog repository port."""

    def __init__(self, catalog: ServiceCatalog) -> None:
        self._catalog = catalog

    def get_service(self, service_id: UUID) -> Service | None:
        return next(
            (service for service in self._catalog.services if service.id == service_id),
            None,
        )

    def list_services(
        self,
        *,
        tier: ServiceTier | None = None,
        kind: ServiceKind | None = None,
        status: ServiceStatus | None = None,
    ) -> Sequence[Service]:
        services = sorted(self._catalog.services, key=lambda service: service.name)
        return tuple(
            service
            for service in services
            if (tier is None or service.tier is tier)
            and (kind is None or service.kind is kind)
            and (status is None or service.status is status)
        )

    def list_dependencies(self) -> Sequence[ServiceDependency]:
        return self._catalog.dependencies

    def dependencies_for(self, service_id: UUID) -> Sequence[ServiceDependency]:
        return tuple(
            dependency
            for dependency in self._catalog.dependencies
            if dependency.source_service_id == service_id
        )

    def get_workflow(self, workflow_id: UUID) -> Workflow | None:
        return next(
            (workflow for workflow in self._catalog.workflows if workflow.id == workflow_id),
            None,
        )

    def list_workflows(self) -> Sequence[Workflow]:
        return tuple(sorted(self._catalog.workflows, key=lambda workflow: workflow.name))


def _repository() -> FakeCatalogRepository:
    return FakeCatalogRepository(build_synthetic_catalog())


def _collect_services(limit: int) -> list[Service]:
    repository = _repository()
    collected: list[Service] = []
    cursor: str | None = None
    while True:
        page = ListServices(repository).execute(ListServicesQuery(limit=limit, cursor=cursor))
        collected.extend(page.items)
        if page.next_cursor is None:
            return collected
        cursor = page.next_cursor


def test_list_services_returns_sorted_catalog() -> None:
    page = ListServices(_repository()).execute(ListServicesQuery(limit=100))

    assert len(page.items) == 9
    assert [service.name for service in page.items] == sorted(
        service.name for service in page.items
    )
    assert page.next_cursor is None


@pytest.mark.parametrize(
    ("tier", "kind", "status", "expected"),
    [
        (ServiceTier.CRITICAL, None, None, 6),
        (None, ServiceKind.EHR, None, 1),
        (None, None, ServiceStatus.MAJOR_OUTAGE, 0),
        (ServiceTier.MEDIUM, ServiceKind.EHR, None, 0),
    ],
)
def test_list_services_applies_filters(
    tier: ServiceTier | None,
    kind: ServiceKind | None,
    status: ServiceStatus | None,
    expected: int,
) -> None:
    page = ListServices(_repository()).execute(
        ListServicesQuery(limit=100, tier=tier, kind=kind, status=status)
    )

    assert len(page.items) == expected


@pytest.mark.parametrize("limit", [1, 2, 4])
def test_list_services_walks_every_page_without_duplicates(limit: int) -> None:
    services = _collect_services(limit)

    assert len(services) == 9
    assert len({service.id for service in services}) == 9
    assert [service.name for service in services] == sorted(service.name for service in services)


def test_list_services_rejects_invalid_cursor() -> None:
    with pytest.raises(InvalidCursor):
        ListServices(_repository()).execute(
            ListServicesQuery(cursor=encode_cursor({"name": "only"}))
        )


def test_list_services_rejects_limit_outside_contract() -> None:
    with pytest.raises(InvalidRequest):
        ListServices(_repository()).execute(ListServicesQuery(limit=0))


def test_get_service_returns_dependencies_and_dependents() -> None:
    repository = _repository()
    catalog = build_synthetic_catalog()
    ehr = next(service for service in catalog.services if service.name == "Synthetic EHR API")
    core = next(
        service for service in catalog.services if service.name == "Synthetic Core Database"
    )

    ehr_detail = GetService(repository).execute(ehr.id)
    core_detail = GetService(repository).execute(core.id)

    assert ehr_detail.service == ehr
    assert len(ehr_detail.dependencies) == 3
    assert ehr_detail.dependents == ()
    assert len(core_detail.dependencies) == 0
    assert len(core_detail.dependents) == 3
    assert all(dependency.target_service_id == core.id for dependency in core_detail.dependents)


def test_get_service_rejects_unknown_identifier() -> None:
    with pytest.raises(ResourceNotFound):
        GetService(_repository()).execute(UUID(int=999))


def test_list_workflows_returns_sorted_workflows() -> None:
    page = ListWorkflows(_repository()).execute(ListWorkflowsQuery(limit=100))

    assert len(page.items) == 5
    assert [workflow.name for workflow in page.items] == sorted(
        workflow.name for workflow in page.items
    )
    assert all(workflow.service_ids for workflow in page.items)
    assert page.next_cursor is None


def test_list_workflows_walks_every_page_without_duplicates() -> None:
    repository = _repository()
    collected: list[Workflow] = []
    cursor: str | None = None
    while True:
        page = ListWorkflows(repository).execute(ListWorkflowsQuery(limit=2, cursor=cursor))
        collected.extend(page.items)
        if page.next_cursor is None:
            break
        cursor = page.next_cursor

    assert len(collected) == 5
    assert len({workflow.id for workflow in collected}) == 5


def test_list_workflows_rejects_invalid_input() -> None:
    repository = _repository()

    with pytest.raises(InvalidCursor):
        ListWorkflows(repository).execute(
            ListWorkflowsQuery(cursor=encode_cursor({"name": "only"}))
        )
    with pytest.raises(InvalidRequest):
        ListWorkflows(repository).execute(ListWorkflowsQuery(limit=101))
