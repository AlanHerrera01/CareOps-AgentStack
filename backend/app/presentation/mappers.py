"""Mapping from domain entities to public response contracts."""

from app.application.pagination import Page
from app.application.use_cases.catalog import ServiceDetail
from app.application.use_cases.incidents import IncidentDetail
from app.domain.catalog import Service, ServiceDependency, Workflow
from app.domain.incidents import Incident, IncidentService
from app.presentation.schemas.catalog import (
    ServiceDependencyResponse,
    ServiceDetailResponse,
    ServiceListResponse,
    ServiceResponse,
    WorkflowListResponse,
    WorkflowResponse,
)
from app.presentation.schemas.incidents import (
    IncidentDetailResponse,
    IncidentListResponse,
    IncidentResponse,
    IncidentServiceResponse,
)


def service_response(service: Service) -> ServiceResponse:
    """Map a service entity to its public contract."""
    return ServiceResponse(
        id=service.id,
        name=service.name,
        kind=service.kind,
        tier=service.tier,
        status=service.status,
        owner_team=service.owner_team,
        synthetic=service.synthetic,
    )


def dependency_response(dependency: ServiceDependency) -> ServiceDependencyResponse:
    """Map a dependency edge to its public contract."""
    return ServiceDependencyResponse(
        id=dependency.id,
        source_service_id=dependency.source_service_id,
        target_service_id=dependency.target_service_id,
        kind=dependency.kind,
        critical=dependency.critical,
        description=dependency.description,
    )


def service_detail_response(detail: ServiceDetail) -> ServiceDetailResponse:
    """Map a service detail result to its public contract."""
    return ServiceDetailResponse(
        service=service_response(detail.service),
        dependencies=[dependency_response(item) for item in detail.dependencies],
        dependents=[dependency_response(item) for item in detail.dependents],
    )


def service_list_response(page: Page[Service]) -> ServiceListResponse:
    """Map a service page to its public contract."""
    return ServiceListResponse(
        items=[service_response(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


def workflow_response(workflow: Workflow) -> WorkflowResponse:
    """Map a workflow entity to its public contract."""
    return WorkflowResponse(
        id=workflow.id,
        name=workflow.name,
        category=workflow.category,
        criticality=workflow.criticality,
        service_ids=list(workflow.service_ids),
    )


def workflow_list_response(page: Page[Workflow]) -> WorkflowListResponse:
    """Map a workflow page to its public contract."""
    return WorkflowListResponse(
        items=[workflow_response(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


def incident_response(incident: Incident) -> IncidentResponse:
    """Map an incident entity to its public contract."""
    return IncidentResponse(
        id=incident.id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status=incident.status,
        reported_by=incident.reported_by,
        detected_at=incident.detected_at,
        started_at=incident.started_at,
        resolved_at=incident.resolved_at,
        synthetic=incident.synthetic,
    )


def incident_service_response(link: IncidentService) -> IncidentServiceResponse:
    """Map an incident-service association to its public contract."""
    return IncidentServiceResponse(
        incident_id=link.incident_id,
        service_id=link.service_id,
        impact=link.impact,
        added_by=link.added_by,
        created_at=link.created_at,
    )


def incident_detail_response(detail: IncidentDetail) -> IncidentDetailResponse:
    """Map an incident detail result to its public contract."""
    return IncidentDetailResponse(
        incident=incident_response(detail.incident),
        affected_services=[incident_service_response(item) for item in detail.affected_services],
    )


def incident_list_response(page: Page[Incident]) -> IncidentListResponse:
    """Map an incident page to its public contract."""
    return IncidentListResponse(
        items=[incident_response(item) for item in page.items],
        next_cursor=page.next_cursor,
    )
