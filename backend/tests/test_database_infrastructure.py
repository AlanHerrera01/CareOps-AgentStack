"""Tests for migrations, engine hardening, sessions and datetime mapping."""

from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import cast
from uuid import UUID

import pytest
from sqlalchemy import func, inspect, select, text
from sqlalchemy.engine import Dialect, Engine
from sqlalchemy.exc import IntegrityError, OperationalError

from app.core.config import Settings
from app.infrastructure.catalog.seed import seed_catalog
from app.infrastructure.database.engine import (
    DatabaseConfigurationError,
    create_database_engine,
)
from app.infrastructure.database.migrations import (
    Migration,
    MigrationError,
    apply_migrations,
    discover_migrations,
)
from app.infrastructure.database.models import ServiceRow, UtcDateTime
from app.infrastructure.database.session import Database

SERVICE_ID = str(UUID(int=1))
NAIVE_TIMESTAMP = datetime(2026, 1, 1, 12, 0)  # noqa: DTZ001 - naive on purpose


@pytest.fixture
def empty_engine(database_settings: Settings) -> Iterator[Engine]:
    """Provide an engine whose schema has not been migrated yet."""
    engine = create_database_engine(database_settings)
    try:
        yield engine
    finally:
        engine.dispose()


def test_discover_migrations_returns_versions_in_order() -> None:
    migrations = discover_migrations()

    assert tuple(migration.version for migration in migrations) == (
        "0001_catalog",
        "0002_incidents",
    )
    assert all(migration.sql for migration in migrations)


def test_discover_migrations_ignores_non_sql_files(tmp_path: Path) -> None:
    (tmp_path / "0001_ok.sql").write_text("SELECT 1;", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("not a migration", encoding="utf-8")

    migrations = discover_migrations(tmp_path)

    assert tuple(migration.version for migration in migrations) == ("0001_ok",)


def test_discover_migrations_rejects_missing_directory(tmp_path: Path) -> None:
    with pytest.raises(MigrationError, match="does not exist"):
        discover_migrations(tmp_path / "missing")


def test_discover_migrations_rejects_empty_directory(tmp_path: Path) -> None:
    with pytest.raises(MigrationError, match="No migrations found"):
        discover_migrations(tmp_path)


def test_discover_migrations_rejects_invalid_file_name(tmp_path: Path) -> None:
    (tmp_path / "initial.sql").write_text("SELECT 1;", encoding="utf-8")

    with pytest.raises(MigrationError, match="Invalid migration file name"):
        discover_migrations(tmp_path)


def test_apply_migrations_is_idempotent(empty_engine: Engine) -> None:
    first = apply_migrations(empty_engine)
    second = apply_migrations(empty_engine)

    assert first == ("0001_catalog", "0002_incidents")
    assert second == ()
    assert "services" in inspect(empty_engine).get_table_names()


def test_apply_migrations_rolls_back_the_failed_migration(
    empty_engine: Engine,
    tmp_path: Path,
) -> None:
    good = Migration(
        "0001_ok",
        _write_sql_file(tmp_path, "ok", "CREATE TABLE ok (id INTEGER);"),
    )
    bad = Migration(
        "0002_bad",
        _write_sql_file(tmp_path, "bad", "CREATE TABLE bad (id INTEGER); THIS IS NOT SQL;"),
    )

    with pytest.raises(OperationalError):
        apply_migrations(empty_engine, (good, bad))

    tables = set(inspect(empty_engine).get_table_names())
    assert "ok" in tables
    assert "bad" not in tables
    with empty_engine.connect() as connection:
        versions = tuple(
            connection.exec_driver_sql(
                "SELECT version FROM schema_migrations ORDER BY version"
            ).scalars()
        )
    assert versions == ("0001_ok",)


def test_apply_migrations_rejects_duplicate_versions(
    empty_engine: Engine,
    tmp_path: Path,
) -> None:
    migration = Migration("0001_duplicate", _write_sql_file(tmp_path, "duplicate", "SELECT 1;"))

    with pytest.raises(MigrationError, match="Duplicate migration versions"):
        apply_migrations(empty_engine, (migration, migration))


def test_apply_migrations_rejects_empty_sequence(empty_engine: Engine) -> None:
    with pytest.raises(MigrationError, match="No migrations were provided"):
        apply_migrations(empty_engine, ())


def test_apply_migrations_rejects_empty_sql(empty_engine: Engine, tmp_path: Path) -> None:
    migration = Migration("0001_empty", _write_sql_file(tmp_path, "empty", "   "))

    with pytest.raises(MigrationError, match="no SQL statements"):
        apply_migrations(empty_engine, (migration,))


def test_engine_rejects_non_sqlite_settings() -> None:
    settings = Settings.model_construct(database_url="postgresql://careops@localhost/careops")

    with pytest.raises(DatabaseConfigurationError, match="Only SQLite"):
        create_database_engine(settings)


def test_engine_creates_the_database_parent_directory(tmp_path: Path) -> None:
    database_path = tmp_path / "nested" / "careops.db"
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
    )

    engine = create_database_engine(settings)
    try:
        assert database_path.parent.is_dir()
    finally:
        engine.dispose()


def test_engine_supports_in_memory_databases() -> None:
    settings = Settings(_env_file=None, database_url="sqlite+pysqlite:///:memory:")
    database = Database(create_database_engine(settings))
    try:
        assert database.initialize() == ("0001_catalog", "0002_incidents")
        with database.session_scope() as session:
            seed_catalog(session)
            assert session.scalar(select(func.count()).select_from(ServiceRow)) == 9
    finally:
        database.close()


def test_engine_enforces_foreign_keys(database: Database) -> None:
    with pytest.raises(IntegrityError), database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO service_dependencies "
                "(id, source_service_id, target_service_id, kind, critical, description) "
                "VALUES (:id, :source, :target, 'sync', 1, 'Unknown endpoint')"
            ),
            {"id": "dep-1", "source": SERVICE_ID, "target": "missing-service"},
        )


def test_session_scope_commits(database: Database) -> None:
    with database.session_scope() as session:
        session.add(_service_row("Committed Service"))

    with database.session_scope() as session:
        assert session.get(ServiceRow, SERVICE_ID) is not None


def test_session_scope_rolls_back(database: Database) -> None:
    with pytest.raises(RuntimeError, match="boom"), database.session_scope() as session:
        session.add(_service_row("Rolled Back Service"))
        raise RuntimeError("boom")

    with database.session_scope() as session:
        assert session.get(ServiceRow, SERVICE_ID) is None


def test_session_factory_returns_independent_sessions(database: Database) -> None:
    first = database.session()
    second = database.session()
    try:
        assert first is not second
    finally:
        first.close()
        second.close()


def test_utc_datetime_bind_and_result_handling() -> None:
    utc_type = UtcDateTime()
    dialect = cast(Dialect, None)
    aware = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)

    assert utc_type.process_bind_param(None, dialect) is None
    assert utc_type.process_bind_param(aware, dialect) == NAIVE_TIMESTAMP
    with pytest.raises(ValueError, match="timezone-aware"):
        utc_type.process_bind_param(NAIVE_TIMESTAMP, dialect)

    assert utc_type.process_result_value(None, dialect) is None
    assert utc_type.process_result_value(NAIVE_TIMESTAMP, dialect) == aware
    assert utc_type.process_result_value(aware, dialect) == aware


def _service_row(name: str) -> ServiceRow:
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    return ServiceRow(
        id=SERVICE_ID,
        name=name,
        kind="ehr",
        tier="critical",
        owner_team="Clinical Platforms",
        status="operational",
        synthetic=True,
        created_at=now,
        updated_at=now,
    )


def _write_sql_file(directory: Path, name: str, content: str) -> Path:
    path = directory / f"0001_{name}.sql"
    path.write_text(content, encoding="utf-8")
    return path
