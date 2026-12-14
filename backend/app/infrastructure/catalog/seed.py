"""Deterministic synthetic catalog used by the demo and repository tests."""

from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy.orm import Session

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
from app.infrastructure.database.models import (
    ServiceDependencyRow,
    ServiceRow,
    WorkflowRow,
    WorkflowServiceRow,
)

_NAMESPACE = uuid5(NAMESPACE_URL, "https://careops.local/synthetic-catalog")
_SEEDED_AT = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)


def _stable_id(key: str) -> UUID:
    return uuid5(_NAMESPACE, key)


def _service(
    key: str,
    name: str,
    kind: ServiceKind,
    tier: ServiceTier,
    owner_team: str,
) -> Service:
    return Service(
        id=_stable_id(f"service:{key}"),
        name=name,
        kind=kind,
        tier=tier,
        owner_team=owner_team,
        status=ServiceStatus.OPERATIONAL,
        created_at=_SEEDED_AT,
        updated_at=_SEEDED_AT,
    )


_SERVICES: dict[str, Service] = {
    "ehr-api": _service(
        "ehr-api",
        "Synthetic EHR API",
        ServiceKind.EHR,
        ServiceTier.CRITICAL,
        "Clinical Platforms",
    ),
    "integration-gateway": _service(
        "integration-gateway",
        "Synthetic Integration Gateway",
        ServiceKind.INTEGRATION,
        ServiceTier.CRITICAL,
        "Integration Services",
    ),
    "order-connector": _service(
        "order-connector",
        "Synthetic Order Connector",
        ServiceKind.INTEGRATION,
        ServiceTier.CRITICAL,
        "Integration Services",
    ),
    "pharmacy-verification": _service(
        "pharmacy-verification",
        "Synthetic Pharmacy Verification",
        ServiceKind.PHARMACY,
        ServiceTier.HIGH,
        "Pharmacy Systems",
    ),
    "identity-service": _service(
        "identity-service",
        "Synthetic Identity Service",
        ServiceKind.IDENTITY,
        ServiceTier.CRITICAL,
        "Identity and Access",
    ),
    "laboratory-information-system": _service(
        "laboratory-information-system",
        "Synthetic Laboratory Information System",
        ServiceKind.LIS,
        ServiceTier.HIGH,
        "Laboratory Systems",
    ),
    "picture-archiving-system": _service(
        "picture-archiving-system",
        "Synthetic Picture Archiving System",
        ServiceKind.PACS,
        ServiceTier.MEDIUM,
        "Imaging Systems",
    ),
    "core-database": _service(
        "core-database",
        "Synthetic Core Database",
        ServiceKind.DATABASE,
        ServiceTier.CRITICAL,
        "Data Platform",
    ),
    "clinical-network": _service(
        "clinical-network",
        "Synthetic Clinical Network",
        ServiceKind.NETWORK,
        ServiceTier.CRITICAL,
        "Network Operations",
    ),
}

_DEPENDENCIES: tuple[tuple[str, str, DependencyKind, bool, str], ...] = (
    (
        "ehr-api",
        "core-database",
        DependencyKind.DATA,
        True,
        "Clinical records require the core database.",
    ),
    (
        "ehr-api",
        "identity-service",
        DependencyKind.SYNC,
        True,
        "Order entry is blocked without authentication.",
    ),
    (
        "ehr-api",
        "integration-gateway",
        DependencyKind.SYNC,
        True,
        "Order exchange uses the integration gateway.",
    ),
    (
        "integration-gateway",
        "identity-service",
        DependencyKind.SYNC,
        True,
        "Gateway requests must be authenticated.",
    ),
    (
        "integration-gateway",
        "clinical-network",
        DependencyKind.NETWORK,
        True,
        "Gateway traffic crosses the clinical network.",
    ),
    (
        "order-connector",
        "integration-gateway",
        DependencyKind.SYNC,
        True,
        "Orders are submitted through the gateway.",
    ),
    (
        "pharmacy-verification",
        "order-connector",
        DependencyKind.ASYNC,
        True,
        "Verified orders arrive through the connector.",
    ),
    (
        "pharmacy-verification",
        "core-database",
        DependencyKind.DATA,
        True,
        "Verification reads medication reference data.",
    ),
    (
        "laboratory-information-system",
        "core-database",
        DependencyKind.DATA,
        True,
        "Results are stored in the core database.",
    ),
    (
        "picture-archiving-system",
        "clinical-network",
        DependencyKind.NETWORK,
        False,
        "Imaging retrieval uses the clinical network.",
    ),
)

_WORKFLOWS: tuple[tuple[str, str, WorkflowCategory, Criticality, tuple[str, ...]], ...] = (
    (
        "medication-order-processing",
        "Medication order processing",
        WorkflowCategory.PHARMACY,
        Criticality.CRITICAL,
        (
            "order-connector",
            "integration-gateway",
            "pharmacy-verification",
            "ehr-api",
        ),
    ),
    (
        "patient-identity-verification",
        "Patient identity verification",
        WorkflowCategory.ACCESS,
        Criticality.CRITICAL,
        ("identity-service", "ehr-api"),
    ),
    (
        "laboratory-result-delivery",
        "Laboratory result delivery",
        WorkflowCategory.DIAGNOSTIC,
        Criticality.HIGH,
        (
            "laboratory-information-system",
            "core-database",
            "integration-gateway",
        ),
    ),
    (
        "imaging-study-access",
        "Imaging study access",
        WorkflowCategory.DIAGNOSTIC,
        Criticality.MEDIUM,
        ("picture-archiving-system", "clinical-network"),
    ),
    (
        "registration-and-scheduling",
        "Registration and scheduling",
        WorkflowCategory.ADMINISTRATIVE,
        Criticality.HIGH,
        ("ehr-api", "identity-service"),
    ),
)


def build_synthetic_catalog() -> ServiceCatalog:
    """Build the validated synthetic catalog with deterministic identifiers."""
    dependencies = tuple(
        ServiceDependency(
            id=_stable_id(f"dependency:{source}:{target}:{kind.value}"),
            source_service_id=_SERVICES[source].id,
            target_service_id=_SERVICES[target].id,
            kind=kind,
            critical=critical,
            description=description,
        )
        for source, target, kind, critical, description in _DEPENDENCIES
    )
    workflows = tuple(
        Workflow(
            id=_stable_id(f"workflow:{key}"),
            name=name,
            category=category,
            criticality=criticality,
            service_ids=tuple(_SERVICES[service_key].id for service_key in service_keys),
        )
        for key, name, category, criticality, service_keys in _WORKFLOWS
    )
    return ServiceCatalog(
        services=tuple(_SERVICES.values()),
        dependencies=dependencies,
        workflows=workflows,
    )


def seed_catalog(session: Session) -> None:
    """Insert or refresh the synthetic catalog in an idempotent way."""
    catalog = build_synthetic_catalog()

    for service in catalog.services:
        session.merge(
            ServiceRow(
                id=str(service.id),
                name=service.name,
                kind=service.kind.value,
                tier=service.tier.value,
                owner_team=service.owner_team,
                status=service.status.value,
                synthetic=service.synthetic,
                created_at=service.created_at,
                updated_at=service.updated_at,
            )
        )
    for dependency in catalog.dependencies:
        session.merge(
            ServiceDependencyRow(
                id=str(dependency.id),
                source_service_id=str(dependency.source_service_id),
                target_service_id=str(dependency.target_service_id),
                kind=dependency.kind.value,
                critical=dependency.critical,
                description=dependency.description,
            )
        )
    for workflow in catalog.workflows:
        session.merge(
            WorkflowRow(
                id=str(workflow.id),
                name=workflow.name,
                category=workflow.category.value,
                criticality=workflow.criticality.value,
            )
        )
        for position, service_id in enumerate(workflow.service_ids):
            session.merge(
                WorkflowServiceRow(
                    workflow_id=str(workflow.id),
                    service_id=str(service_id),
                    position=position,
                )
            )
    session.flush()
