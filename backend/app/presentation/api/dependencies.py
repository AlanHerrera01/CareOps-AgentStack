"""Shared FastAPI dependencies."""

from typing import Annotated, cast

from fastapi import Depends, Request

from app.application.ports.repositories import (
    IncidentRepository,
    ServiceCatalogRepository,
)
from app.core.config import Settings, get_settings

SettingsDependency = Annotated[Settings, Depends(get_settings)]


def get_catalog_repository(request: Request) -> ServiceCatalogRepository:
    """Return the catalog repository bound to the running application."""
    return cast(ServiceCatalogRepository, request.app.state.catalog_repository)


def get_incident_repository(request: Request) -> IncidentRepository:
    """Return the incident repository bound to the running application."""
    return cast(IncidentRepository, request.app.state.incident_repository)


CatalogRepositoryDependency = Annotated[
    ServiceCatalogRepository,
    Depends(get_catalog_repository),
]
IncidentRepositoryDependency = Annotated[
    IncidentRepository,
    Depends(get_incident_repository),
]
