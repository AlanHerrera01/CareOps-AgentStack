"""Health check endpoint."""

from fastapi import APIRouter

from app.presentation.api.dependencies import SettingsDependency
from app.presentation.schemas.health import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check backend health",
    description=(
        "Report whether the backend process is running. External services are not "
        "checked and are never reported as healthy by this endpoint."
    ),
)
async def get_health(settings: SettingsDependency) -> HealthResponse:
    """Return the current process health status."""
    return HealthResponse(
        status="healthy",
        service=settings.service_name,
        version=settings.app_version,
    )
