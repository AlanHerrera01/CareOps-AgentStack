"""Framework-free catalog entities and value objects."""

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.domain.catalog.enums import (
    Criticality,
    DependencyKind,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    WorkflowCategory,
)
from app.domain.errors import InvariantViolation
from app.domain.shared.time import require_aware, require_non_empty, utc_now


@dataclass(frozen=True, slots=True)
class Service:
    """A synthetic clinical or administrative service."""

    id: UUID
    name: str
    kind: ServiceKind
    tier: ServiceTier
    owner_team: str
    status: ServiceStatus = ServiceStatus.OPERATIONAL
    synthetic: bool = True
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        require_non_empty(self.name, "service.name")
        require_non_empty(self.owner_team, "service.owner_team")
        require_aware(self.created_at, "service.created_at")
        require_aware(self.updated_at, "service.updated_at")
        if not self.synthetic:
            raise InvariantViolation(
                "service.synthetic",
                "Catalog services must be synthetic.",
            )


@dataclass(frozen=True, slots=True)
class ServiceDependency:
    """A directed dependency edge between two synthetic services."""

    id: UUID
    source_service_id: UUID
    target_service_id: UUID
    kind: DependencyKind
    critical: bool
    description: str

    def __post_init__(self) -> None:
        require_non_empty(self.description, "dependency.description")
        if self.source_service_id == self.target_service_id:
            raise InvariantViolation(
                "dependency.self_reference",
                "A service cannot depend on itself.",
            )


@dataclass(frozen=True, slots=True)
class Workflow:
    """A synthetic operational workflow that relies on one or more services."""

    id: UUID
    name: str
    category: WorkflowCategory
    criticality: Criticality
    service_ids: tuple[UUID, ...]

    def __post_init__(self) -> None:
        require_non_empty(self.name, "workflow.name")
        if not self.service_ids:
            raise InvariantViolation(
                "workflow.services_required",
                "A workflow must reference at least one service.",
            )
        if len(set(self.service_ids)) != len(self.service_ids):
            raise InvariantViolation(
                "workflow.duplicate_service",
                "A workflow cannot reference the same service twice.",
            )
