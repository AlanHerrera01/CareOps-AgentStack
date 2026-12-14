"""Composition root that wires infrastructure adapters into HTTP dependencies."""

from collections.abc import Iterator

from fastapi import Request
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.application.errors import StorageUnavailable
from app.application.ports.repositories import CatalogRepository, IncidentRepository
from app.infrastructure.database.session import Database
from app.infrastructure.repositories.catalog import SqlAlchemyCatalogRepository
from app.infrastructure.repositories.incidents import SqlAlchemyIncidentRepository


def get_database(request: Request) -> Database:
    """Return the process-wide database handle created at startup."""
    database = getattr(request.app.state, "database", None)
    if not isinstance(database, Database):
        raise RuntimeError("Database handle is not initialized.")
    return database


def get_session(request: Request) -> Iterator[Session]:
    """Open a short-lived session and translate storage outages safely."""
    database = get_database(request)
    try:
        with database.session_scope() as session:
            yield session
    except OperationalError as exc:
        raise StorageUnavailable("The database is not available.") from exc


def build_catalog_repository(session: Session) -> CatalogRepository:
    """Build a read-only catalog repository for the current request."""
    return SqlAlchemyCatalogRepository(session)


def build_incident_repository(session: Session) -> IncidentRepository:
    """Build an incident repository for the current request."""
    return SqlAlchemyIncidentRepository(session)
