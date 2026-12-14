"""Read-only synthetic catalog endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Path, Query

from app.application.pagination import DEFAULT_LIMIT, MAX_LIMIT
from app.application.use_cases.catalog import (
    GetService,
    ListServices,
    ListServicesQuery,
    ListWorkflows,
    ListWorkflowsQuery,
)
from app.domain.catalog import ServiceKind, ServiceStatus, ServiceTier
from app.presentation.api.dependencies import CatalogRepositoryDep
from app.presentation.mappers import (
    service_detail_response,
    service_list_response,
    workflow_list_response,
)
from app.presentation.schemas.catalog import (
    ServiceDetailResponse,
    ServiceListResponse,
    WorkflowListResponse,
)
from app.presentation.schemas.errors import ErrorResponse

router = APIRouter(prefix="/catalog", tags=["Catalog"])


@router.get(
    "/services",
    response_model=ServiceListResponse,
    summary="List synthetic services",
    description="Return synthetic services ordered by name with filters and cursor pagination.",
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def list_services(
    repository: CatalogRepositoryDep,
    tier: Annotated[ServiceTier | None, Query(description="Filter by business tier.")] = None,
    kind: Annotated[ServiceKind | None, Query(description="Filter by service kind.")] = None,
    status: Annotated[ServiceStatus | None, Query(description="Filter by health status.")] = None,
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    cursor: Annotated[str | None, Query(description="Opaque cursor from a previous page.")] = None,
) -> ServiceListResponse:
    """List services with stable keyset pagination."""
    page = ListServices(repository).execute(
        ListServicesQuery(
            tier=tier,
            kind=kind,
            status=status,
            limit=limit,
            cursor=cursor,
        )
    )
    return service_list_response(page)


@router.get(
    "/services/{service_id}",
    response_model=ServiceDetailResponse,
    summary="Get a synthetic service",
    description="Return one service with its outgoing dependencies and its dependents.",
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def get_service(
    repository: CatalogRepositoryDep,
    service_id: Annotated[UUID, Path(description="Synthetic service identifier.")],
) -> ServiceDetailResponse:
    """Return one service and its direct dependency edges."""
    return service_detail_response(GetService(repository).execute(service_id))


@router.get(
    "/workflows",
    response_model=WorkflowListResponse,
    summary="List synthetic workflows",
    description="Return synthetic workflows with the services they require.",
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def list_workflows(
    repository: CatalogRepositoryDep,
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    cursor: Annotated[str | None, Query(description="Opaque cursor from a previous page.")] = None,
) -> WorkflowListResponse:
    """List workflows with stable keyset pagination."""
    page = ListWorkflows(repository).execute(ListWorkflowsQuery(limit=limit, cursor=cursor))
    return workflow_list_response(page)
