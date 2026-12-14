"""Create, migrate and seed the synthetic CareOps AI database."""

import json
import logging
from dataclasses import asdict, dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.infrastructure.catalog.seed import seed_catalog
from app.infrastructure.database.engine import create_database_engine
from app.infrastructure.database.models import (
    ServiceDependencyRow,
    ServiceRow,
    WorkflowRow,
)
from app.infrastructure.database.session import Database

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class DatabaseInitialization:
    """Outcome of one idempotent database bootstrap."""

    applied_migrations: tuple[str, ...]
    services: int
    dependencies: int
    workflows: int


def initialize_database(settings: Settings) -> DatabaseInitialization:
    """Apply pending migrations and seed the deterministic synthetic catalog."""
    database = Database(create_database_engine(settings))
    try:
        applied = database.initialize()
        with database.session_scope() as session:
            seed_catalog(session)
            result = DatabaseInitialization(
                applied_migrations=applied,
                services=_count(session, ServiceRow),
                dependencies=_count(session, ServiceDependencyRow),
                workflows=_count(session, WorkflowRow),
            )
        return result
    finally:
        database.close()


def main() -> int:
    """Console entry point for local and demo database preparation."""
    settings = get_settings()
    configure_logging(settings.log_level)
    result = initialize_database(settings)
    logger.info(
        "database_initialized",
        extra={
            "applied_migrations": list(result.applied_migrations),
            "services": result.services,
            "dependencies": result.dependencies,
            "workflows": result.workflows,
        },
    )
    print(json.dumps(asdict(result)))
    return 0


def _count(session: Session, model: type[ServiceRow | ServiceDependencyRow | WorkflowRow]) -> int:
    return session.scalar(select(func.count()).select_from(model)) or 0
