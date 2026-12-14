"""Read-only service catalog endpoints."""

from fastapi import APIRouter

from app.application.use_cases.catalog import GetService, ListServices
from app.presentation.api.dependencies import CatalogRepositoryDependency
from app.presentation.api.mappers import to_service_response
from app.presentation.schemas.catalog import ServiceListResponse, ServiceResponse

router = APIRouter(prefix="/services", tags=["Services"])


@router.get(
    "",
    response_model=ServiceListResponse,
    summary="List the synthetic service catalog",
)
async def list_services(catalog: CatalogRepositoryDependency) -> ServiceListResponse:
    """Return every synthetic service in operational order."""
    services = ListServices(catalog).execute()
    return ServiceListResponse(
        items=[to_service_response(service) for service in services],
        total=len(services),
    )


@router.get(
    "/{service_id}",
    response_model=ServiceResponse,
    summary="Get one synthetic service",
)
async def get_service(
    service_id: str,
    catalog: CatalogRepositoryDependency,
) -> ServiceResponse:
    """Return one service or a stable not-found envelope."""
    return to_service_response(GetService(catalog).execute(service_id))
