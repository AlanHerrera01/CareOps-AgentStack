"""Public response schemas for the synthetic incident read model."""

from datetime import datetime

from pydantic import BaseModel

from app.domain.incidents.models import (
    EvidenceKind,
    EvidenceSource,
    IncidentStatus,
    Severity,
)
from app.presentation.schemas.catalog import ServiceResponse


class EvidenceResponse(BaseModel):
    """One timestamped observation in an incident timeline."""

    id: str
    observed_at: datetime
    source: EvidenceSource
    kind: EvidenceKind
    summary: str
    detail: str
    confidence: float


class IncidentSummaryResponse(BaseModel):
    """Compact incident representation used by the list endpoint."""

    id: str
    code: str
    title: str
    summary: str
    severity: Severity
    status: IncidentStatus
    started_at: datetime
    detected_at: datetime
    owner: str
    affected_service_ids: list[str]
    evidence_count: int


class IncidentListResponse(BaseModel):
    """Paginated incident list with the total matching count."""

    items: list[IncidentSummaryResponse]
    total: int
    limit: int
    offset: int


class IncidentDetailResponse(IncidentSummaryResponse):
    """Incident joined with affected services and the full evidence timeline."""

    affected_services: list[ServiceResponse]
    evidence: list[EvidenceResponse]
