"""Tests for deterministic catalog seeding and database bootstrap."""

import json
from pathlib import Path

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.infrastructure.catalog.seed import build_synthetic_catalog, seed_catalog
from app.infrastructure.database import bootstrap
from app.infrastructure.database.bootstrap import DatabaseInitialization, initialize_database
from app.infrastructure.database.models import (
    ServiceDependencyRow,
    ServiceRow,
    WorkflowRow,
)
from app.infrastructure.database.session import Database


def test_build_synthetic_catalog_is_deterministic() -> None:
    first = build_synthetic_catalog()
    second = build_synthetic_catalog()

    assert first == second
    assert first.service_ids == second.service_ids


def test_seed_catalog_is_idempotent(seeded_database: Database) -> None:
    with seeded_database.session_scope() as session:
        counts_before = _counts(session)
        seed_catalog(session)
        counts_after = _counts(session)

    assert counts_before == (9, 10, 5)
    assert counts_after == counts_before


def test_seed_catalog_refreshes_existing_rows(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    service = catalog.services[0]

    with seeded_database.session_scope() as session:
        row = session.get(ServiceRow, str(service.id))
        assert row is not None
        row.status = "major_outage"
        row.name = "Mutated name"

    with seeded_database.session_scope() as session:
        seed_catalog(session)

    with seeded_database.session_scope() as session:
        row = session.get(ServiceRow, str(service.id))
        assert row is not None
        assert row.status == "operational"
        assert row.name == service.name


def test_initialize_database_migrates_and_seeds_once(tmp_path: Path) -> None:
    database_path = tmp_path / "bootstrap.db"
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
    )

    first = initialize_database(settings)
    second = initialize_database(settings)

    assert first == DatabaseInitialization(
        applied_migrations=("0001_catalog", "0002_incidents"),
        services=9,
        dependencies=10,
        workflows=5,
    )
    assert second == DatabaseInitialization(
        applied_migrations=(),
        services=9,
        dependencies=10,
        workflows=5,
    )
    assert database_path.is_file()


def test_main_prints_initialization_summary(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    database_path = tmp_path / "cli.db"
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
    )
    monkeypatch.setattr(bootstrap, "get_settings", lambda: settings)

    exit_code = bootstrap.main()

    assert exit_code == 0
    output_lines = capsys.readouterr().out.strip().splitlines()
    payload = json.loads(output_lines[-1])
    assert payload == {
        "applied_migrations": ["0001_catalog", "0002_incidents"],
        "services": 9,
        "dependencies": 10,
        "workflows": 5,
    }


def _counts(session: Session) -> tuple[int, int, int]:
    return (
        session.scalar(select(func.count()).select_from(ServiceRow)) or 0,
        session.scalar(select(func.count()).select_from(ServiceDependencyRow)) or 0,
        session.scalar(select(func.count()).select_from(WorkflowRow)) or 0,
    )
