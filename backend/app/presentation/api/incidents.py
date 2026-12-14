"""Read-only synthetic incident endpoints."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query

from app.application.pagination import DEFAULT_LIMIT, MAX_LIMIT
from app.application.use_cases.incidents import (
    GetIncident,
    ListIncidents,
    ListIncidentsQuery,
)
from app.domain.incidents import IncidentSeverity, IncidentStatus
from app.presentation.api.dependencies import IncidentRepositoryDep
from app.presentation.mappers import incident_detail_response, incident_list_response
from app.presentation.schemas.errors import ErrorResponse
from app.presentation.schemas.incidents import IncidentDetailResponse, IncidentListResponse

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get(
    "",
    response_model=IncidentListResponse,
    summary="List synthetic incidents",
    description="Return synthetic incidents ordered by detection time, newest first.",
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def list_incidents(
    repository: IncidentRepositoryDep,
    status: Annotated[
        IncidentStatus | None, Query(description="Filter by lifecycle status.")
    ] = None,
    severity: Annotated[IncidentSeverity | None, Query(description="Filter by severity.")] = None,
    detected_from: Annotated[
        datetime | None,
        Query(alias="from", description="Only incidents detected at or after this UTC instant."),
    ] = None,
    detected_to: Annotated[
        datetime | None,
        Query(alias="to", description="Only incidents detected at or before this UTC instant."),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    cursor: Annotated[str | None, Query(description="Opaque cursor from a previous page.")] = None,
) -> IncidentListResponse:
    """List incidents with stable keyset pagination."""
    page = ListIncidents(repository).execute(
        ListIncidentsQuery(
            status=status,
            severity=severity,
            detected_from=detected_from,
            detected_to=detected_to,
            limit=limit,
            cursor=cursor,
        )
    )
    return incident_list_response(page)


@router.get(
    "/{incident_id}",
    response_model=IncidentDetailResponse,
    summary="Get a synthetic incident",
    description="Return one incident with the services associated with it.",
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def get_incident(
    repository: IncidentRepositoryDep,
    incident_id: Annotated[UUID, Path(description="Synthetic incident identifier.")],
) -> IncidentDetailResponse:
    """Return one incident and its affected services."""
    return incident_detail_response(GetIncident(repository).execute(incident_id))
