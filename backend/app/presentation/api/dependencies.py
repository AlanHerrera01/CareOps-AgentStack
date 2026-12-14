"""FastAPI dependency aliases for the HTTP API."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.ports.repositories import CatalogRepository, IncidentRepository
from app.composition import build_catalog_repository, build_incident_repository, get_session

SessionDep = Annotated[Session, Depends(get_session)]


def get_catalog_repository(session: SessionDep) -> CatalogRepository:
    """Return the catalog repository bound to the request session."""
    return build_catalog_repository(session)


def get_incident_repository(session: SessionDep) -> IncidentRepository:
    """Return the incident repository bound to the request session."""
    return build_incident_repository(session)


CatalogRepositoryDep = Annotated[CatalogRepository, Depends(get_catalog_repository)]
IncidentRepositoryDep = Annotated[IncidentRepository, Depends(get_incident_repository)]
