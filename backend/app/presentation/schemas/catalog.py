"""Public contracts for the synthetic catalog."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.catalog import (
    Criticality,
    DependencyKind,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    WorkflowCategory,
)


class ServiceResponse(BaseModel):
    """A synthetic service exposed by the read-only API."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "6f1c2e4a-0f5d-4d1e-9b7a-2f0f3f9c1a11",
                "name": "Synthetic EHR API",
                "kind": "ehr",
                "tier": "critical",
                "status": "degraded",
                "owner_team": "Clinical Platforms",
                "synthetic": True,
            }
        }
    )

    id: UUID = Field(description="Stable synthetic identifier.")
    name: str = Field(description="Human-readable service name.")
    kind: ServiceKind = Field(description="Service category.")
    tier: ServiceTier = Field(description="Business criticality tier.")
    status: ServiceStatus = Field(description="Current synthetic health status.")
    owner_team: str = Field(description="Team accountable for the service.")
    synthetic: bool = Field(description="Always true; the API never exposes real data.")


class ServiceDependencyResponse(BaseModel):
    """A directed dependency edge between two synthetic services."""

    id: UUID = Field(description="Stable synthetic identifier.")
    source_service_id: UUID = Field(description="Service that depends on another.")
    target_service_id: UUID = Field(description="Service being depended on.")
    kind: DependencyKind = Field(description="Dependency mechanism.")
    critical: bool = Field(description="Whether the edge is critical for care delivery.")
    description: str = Field(description="Synthetic explanation of the dependency.")


class ServiceDetailResponse(BaseModel):
    """A service with its outgoing and incoming dependencies."""

    service: ServiceResponse
    dependencies: list[ServiceDependencyResponse] = Field(
        description="Services this service depends on."
    )
    dependents: list[ServiceDependencyResponse] = Field(
        description="Services that depend on this service."
    )


class ServiceListResponse(BaseModel):
    """Paged list of synthetic services."""

    items: list[ServiceResponse]
    next_cursor: str | None = Field(
        default=None,
        description="Opaque cursor for the next page, or null on the last page.",
    )


class WorkflowResponse(BaseModel):
    """A synthetic workflow and the services it requires."""

    id: UUID = Field(description="Stable synthetic identifier.")
    name: str = Field(description="Human-readable workflow name.")
    category: WorkflowCategory = Field(description="Workflow category.")
    criticality: Criticality = Field(description="Business criticality.")
    service_ids: list[UUID] = Field(description="Ordered services required by the workflow.")


class WorkflowListResponse(BaseModel):
    """Paged list of synthetic workflows."""

    items: list[WorkflowResponse]
    next_cursor: str | None = Field(
        default=None,
        description="Opaque cursor for the next page, or null on the last page.",
    )
