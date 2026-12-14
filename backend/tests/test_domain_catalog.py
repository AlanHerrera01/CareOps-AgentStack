"""Invariant tests for catalog entities and the catalog aggregate."""

from dataclasses import replace
from datetime import datetime
from typing import Any
from uuid import UUID

import pytest

from app.domain.catalog import (
    Criticality,
    DependencyKind,
    Service,
    ServiceCatalog,
    ServiceDependency,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    Workflow,
    WorkflowCategory,
)
from app.domain.errors import InvariantViolation
from app.infrastructure.catalog.seed import build_synthetic_catalog

SERVICE_A = UUID(int=1)
SERVICE_B = UUID(int=2)
SERVICE_C = UUID(int=3)
DEPENDENCY_ID = UUID(int=11)
WORKFLOW_ID = UUID(int=21)


def _replace_service(service: Service, **changes: Any) -> Service:
    return replace(service, **changes)


def _service(
    service_id: UUID = SERVICE_A,
    name: str = "Synthetic EHR API",
    kind: ServiceKind = ServiceKind.EHR,
    tier: ServiceTier = ServiceTier.CRITICAL,
    owner_team: str = "Clinical Platforms",
) -> Service:
    return Service(
        id=service_id,
        name=name,
        kind=kind,
        tier=tier,
        owner_team=owner_team,
    )


def _dependency(
    dependency_id: UUID = DEPENDENCY_ID,
    source: UUID = SERVICE_A,
    target: UUID = SERVICE_B,
    kind: DependencyKind = DependencyKind.SYNC,
    description: str = "Synthetic dependency.",
) -> ServiceDependency:
    return ServiceDependency(
        id=dependency_id,
        source_service_id=source,
        target_service_id=target,
        kind=kind,
        critical=True,
        description=description,
    )


def _workflow(
    workflow_id: UUID = WORKFLOW_ID,
    name: str = "Medication order processing",
    service_ids: tuple[UUID, ...] = (SERVICE_A,),
) -> Workflow:
    return Workflow(
        id=workflow_id,
        name=name,
        category=WorkflowCategory.PHARMACY,
        criticality=Criticality.CRITICAL,
        service_ids=service_ids,
    )


def test_service_defaults_to_synthetic_and_operational() -> None:
    service = _service()

    assert service.status is ServiceStatus.OPERATIONAL
    assert service.synthetic is True
    assert service.created_at.tzinfo is not None


@pytest.mark.parametrize("field_name", ["name", "owner_team"])
def test_service_rejects_empty_text(field_name: str) -> None:
    with pytest.raises(InvariantViolation, match="must not be empty"):
        _replace_service(_service(), **{field_name: "   "})


@pytest.mark.parametrize("field_name", ["created_at", "updated_at"])
def test_service_rejects_naive_timestamps(field_name: str) -> None:
    with pytest.raises(InvariantViolation, match="timezone-aware"):
        _replace_service(
            _service(),
            **{field_name: datetime(2026, 1, 1)},  # noqa: DTZ001 - naive on purpose
        )


def test_service_rejects_non_synthetic_records() -> None:
    with pytest.raises(InvariantViolation, match="must be synthetic"):
        replace(_service(), synthetic=False)


def test_dependency_accepts_cross_service_edge() -> None:
    dependency = _dependency(kind=DependencyKind.DATA)

    assert dependency.source_service_id != dependency.target_service_id
    assert dependency.critical is True


def test_dependency_rejects_self_reference() -> None:
    with pytest.raises(InvariantViolation, match="cannot depend on itself"):
        _dependency(target=SERVICE_A)


def test_dependency_rejects_empty_description() -> None:
    with pytest.raises(InvariantViolation, match="must not be empty"):
        _dependency(description=" ")


def test_workflow_accepts_ordered_services() -> None:
    workflow = _workflow(service_ids=(SERVICE_A, SERVICE_B))

    assert workflow.service_ids == (SERVICE_A, SERVICE_B)


def test_workflow_rejects_empty_name() -> None:
    with pytest.raises(InvariantViolation, match="must not be empty"):
        _workflow(name="")


def test_workflow_requires_at_least_one_service() -> None:
    with pytest.raises(InvariantViolation, match="at least one service"):
        _workflow(service_ids=())


def test_workflow_rejects_duplicate_services() -> None:
    with pytest.raises(InvariantViolation, match="same service twice"):
        _workflow(service_ids=(SERVICE_A, SERVICE_A))


def test_synthetic_catalog_is_valid_and_exposes_service_ids() -> None:
    catalog = build_synthetic_catalog()

    assert len(catalog.services) == 9
    assert len(catalog.dependencies) == 10
    assert len(catalog.workflows) == 5
    assert catalog.service_ids == frozenset(service.id for service in catalog.services)


def test_catalog_rejects_duplicate_service_ids() -> None:
    with pytest.raises(InvariantViolation, match="duplicate service identifiers"):
        ServiceCatalog(
            services=(_service(), _service(name="Duplicate identifier")),
            dependencies=(),
            workflows=(),
        )


def test_catalog_rejects_duplicate_dependency_ids() -> None:
    with pytest.raises(InvariantViolation, match="duplicate dependency identifiers"):
        ServiceCatalog(
            services=(_service(SERVICE_A), _service(SERVICE_B, name="Other service")),
            dependencies=(
                _dependency(),
                _dependency(source=SERVICE_B, target=SERVICE_A),
            ),
            workflows=(),
        )


def test_catalog_rejects_duplicate_workflow_ids() -> None:
    with pytest.raises(InvariantViolation, match="duplicate workflow identifiers"):
        ServiceCatalog(
            services=(_service(SERVICE_A), _service(SERVICE_B, name="Other service")),
            dependencies=(),
            workflows=(
                _workflow(),
                _workflow(name="Another workflow", service_ids=(SERVICE_B,)),
            ),
        )


def test_catalog_rejects_unknown_dependency_source() -> None:
    with pytest.raises(InvariantViolation, match="unknown source service"):
        ServiceCatalog(
            services=(_service(SERVICE_A), _service(SERVICE_B, name="Other service")),
            dependencies=(_dependency(source=SERVICE_C),),
            workflows=(),
        )


def test_catalog_rejects_unknown_dependency_target() -> None:
    with pytest.raises(InvariantViolation, match="unknown target service"):
        ServiceCatalog(
            services=(_service(SERVICE_A), _service(SERVICE_B, name="Other service")),
            dependencies=(_dependency(target=SERVICE_C),),
            workflows=(),
        )


def test_catalog_rejects_unknown_workflow_service() -> None:
    with pytest.raises(InvariantViolation, match="not in the catalog"):
        ServiceCatalog(
            services=(_service(SERVICE_A),),
            dependencies=(),
            workflows=(_workflow(service_ids=(SERVICE_C,)),),
        )


def test_catalog_rejects_cycles() -> None:
    with pytest.raises(InvariantViolation, match="must be acyclic"):
        ServiceCatalog(
            services=(_service(SERVICE_A), _service(SERVICE_B, name="Other service")),
            dependencies=(
                _dependency(),
                _dependency(dependency_id=UUID(int=12), source=SERVICE_B, target=SERVICE_A),
            ),
            workflows=(),
        )
