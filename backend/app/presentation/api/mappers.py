"""Domain-to-response mapping for the read model."""

from app.application.use_cases.incidents import IncidentDetail
from app.domain.incidents.models import Evidence, Incident, ServiceNode
from app.presentation.schemas.catalog import ServiceResponse
from app.presentation.schemas.incidents import (
    EvidenceResponse,
    IncidentDetailResponse,
    IncidentSummaryResponse,
)


def to_service_response(service: ServiceNode) -> ServiceResponse:
    return ServiceResponse(
        id=service.id,
        name=service.name,
        tier=int(service.tier),
        criticality=service.criticality,
        description=service.description,
        depends_on=list(service.depends_on),
    )


def to_evidence_response(evidence: Evidence) -> EvidenceResponse:
    return EvidenceResponse(
        id=evidence.id,
        observed_at=evidence.observed_at,
        source=evidence.source,
        kind=evidence.kind,
        summary=evidence.summary,
        detail=evidence.detail,
        confidence=evidence.confidence,
    )


def to_incident_summary(incident: Incident) -> IncidentSummaryResponse:
    return IncidentSummaryResponse(
        id=incident.id,
        code=incident.code,
        title=incident.title,
        summary=incident.summary,
        severity=incident.severity,
        status=incident.status,
        started_at=incident.started_at,
        detected_at=incident.detected_at,
        owner=incident.owner,
        affected_service_ids=list(incident.affected_service_ids),
        evidence_count=len(incident.evidence),
    )


def to_incident_detail(detail: IncidentDetail) -> IncidentDetailResponse:
    summary = to_incident_summary(detail.incident)
    return IncidentDetailResponse(
        **summary.model_dump(),
        affected_services=[to_service_response(service) for service in detail.affected_services],
        evidence=[to_evidence_response(item) for item in detail.incident.evidence],
    )
