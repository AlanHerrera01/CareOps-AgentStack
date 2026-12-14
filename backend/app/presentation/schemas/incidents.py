"""Public contracts for synthetic incidents."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.incidents import (
    AddedBy,
    IncidentImpact,
    IncidentSeverity,
    IncidentStatus,
)


class IncidentResponse(BaseModel):
    """A synthetic incident exposed by the read-only API."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "a2f2b7c0-1e3d-4a5b-8c9d-0e1f2a3b4c5d",
                "title": "EHR order entry latency",
                "description": "Synthetic symptom description for the demo scenario.",
                "severity": "sev2",
                "status": "open",
                "reported_by": "Synthetic Operator",
                "detected_at": "2026-12-12T14:00:00Z",
                "started_at": "2026-12-12T14:00:00Z",
                "resolved_at": None,
                "synthetic": True,
            }
        }
    )

    id: UUID = Field(description="Stable synthetic identifier.")
    title: str = Field(description="Short incident title.")
    description: str = Field(description="Synthetic symptom description.")
    severity: IncidentSeverity = Field(description="Incident severity.")
    status: IncidentStatus = Field(description="Current lifecycle status.")
    reported_by: str = Field(description="Synthetic reporter name.")
    detected_at: datetime = Field(description="UTC detection timestamp.")
    started_at: datetime = Field(description="UTC start timestamp.")
    resolved_at: datetime | None = Field(
        default=None,
        description="UTC resolution timestamp, only set for resolved incidents.",
    )
    synthetic: bool = Field(description="Always true; the API never exposes real data.")


class IncidentServiceResponse(BaseModel):
    """Association between an incident and an affected service."""

    incident_id: UUID = Field(description="Incident identifier.")
    service_id: UUID = Field(description="Affected service identifier.")
    impact: IncidentImpact = Field(description="How the service is affected.")
    added_by: AddedBy = Field(description="Actor that created the association.")
    created_at: datetime = Field(description="UTC association timestamp.")


class IncidentDetailResponse(BaseModel):
    """An incident with its affected services."""

    incident: IncidentResponse
    affected_services: list[IncidentServiceResponse]


class IncidentListResponse(BaseModel):
    """Paged list of synthetic incidents."""

    items: list[IncidentResponse]
    next_cursor: str | None = Field(
        default=None,
        description="Opaque cursor for the next page, or null on the last page.",
    )
