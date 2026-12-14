"""Shared pytest fixtures for backend tests."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.infrastructure.catalog.seed import seed_catalog
from app.infrastructure.database.engine import create_database_engine
from app.infrastructure.database.session import Database
from app.main import create_app
from tests.api_context import ApiContext


@pytest.fixture
def database_settings(tmp_path: Path) -> Settings:
    """Point the backend at an isolated SQLite file."""
    database_path = tmp_path / "careops-test.db"
    return Settings(
        _env_file=None,
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
    )


@pytest.fixture
def database(database_settings: Settings) -> Iterator[Database]:
    """Provide a migrated, empty database."""
    instance = Database(create_database_engine(database_settings))
    instance.initialize()
    try:
        yield instance
    finally:
        instance.close()


@pytest.fixture
def seeded_database(database: Database) -> Database:
    """Provide a migrated database with the synthetic catalog."""
    with database.session_scope() as session:
        seed_catalog(session)
    return database


@pytest.fixture
def api(database_settings: Settings) -> Iterator[ApiContext]:
    """Provide a running API instance with a migrated, seeded database."""
    app = create_app(database_settings)
    with TestClient(app) as client:
        database = app.state.database
        if not isinstance(database, Database):
            raise RuntimeError("The API did not initialize a database handle.")
        database.initialize()
        with database.session_scope() as session:
            seed_catalog(session)
        yield ApiContext(client=client, database=database)
