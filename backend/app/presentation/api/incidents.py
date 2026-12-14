"""Read-only incident endpoints."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.application.ports.repositories import IncidentQuery
from app.application.use_cases.incidents import GetIncident, ListIncidents
from app.domain.incidents.models import IncidentStatus, Severity
from app.presentation.api.dependencies import (
    CatalogRepositoryDependency,
    IncidentRepositoryDependency,
)
from app.presentation.api.mappers import to_incident_detail, to_incident_summary
from app.presentation.schemas.incidents import (
    IncidentDetailResponse,
    IncidentListResponse,
)

router = APIRouter(prefix="/incidents", tags=["Incidents"])

_LIMIT = Annotated[int, Query(ge=1, le=100, description="Maximum items per page.")]
_OFFSET = Annotated[int, Query(ge=0, description="Number of items to skip.")]
_SEARCH = Annotated[
    str | None,
    Query(max_length=80, description="Case-insensitive search in code, title and summary."),
]


@router.get(
    "",
    response_model=IncidentListResponse,
    summary="List synthetic incidents",
)
async def list_incidents(
    incidents: IncidentRepositoryDependency,
    severity: Severity | None = None,
    status: IncidentStatus | None = None,
    search: _SEARCH = None,
    limit: _LIMIT = 20,
    offset: _OFFSET = 0,
) -> IncidentListResponse:
    """Return a filtered and paginated incident list, newest first."""
    query = IncidentQuery(severity=severity, status=status, search=search)
    page = ListIncidents(incidents).execute(query, limit=limit, offset=offset)
    return IncidentListResponse(
        items=[to_incident_summary(incident) for incident in page.items],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.get(
    "/{incident_id}",
    response_model=IncidentDetailResponse,
    summary="Get one synthetic incident",
)
async def get_incident(
    incident_id: str,
    incidents: IncidentRepositoryDependency,
    catalog: CatalogRepositoryDependency,
) -> IncidentDetailResponse:
    """Return one incident with affected services and its evidence timeline."""
    detail = GetIncident(incidents, catalog).execute(incident_id)
    return to_incident_detail(detail)
