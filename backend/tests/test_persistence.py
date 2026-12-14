"""SQLite read-model adapter tests."""

import sqlite3
from pathlib import Path

import pytest

from app.application.ports.repositories import IncidentQuery
from app.domain.incidents.models import IncidentStatus, Severity
from app.infrastructure.persistence.sqlite import SqliteDatabase

_INCIDENT_IDS = ("inc-2026-0001", "inc-2026-0002", "inc-2026-0003", "inc-2026-0004")


@pytest.fixture
def database(tmp_path: Path) -> SqliteDatabase:
    database = SqliteDatabase(tmp_path / "careops.db")
    database.initialize()
    return database


def test_seed_is_idempotent(database: SqliteDatabase) -> None:
    catalog = database.service_catalog_repository()
    incidents = database.incident_repository()

    services_before = catalog.list_services()
    first_page = incidents.list_incidents(IncidentQuery(), limit=20, offset=0)

    database.initialize()

    assert catalog.list_services() == services_before
    second_page = incidents.list_incidents(IncidentQuery(), limit=20, offset=0)
    assert second_page == first_page


def test_catalog_is_ordered_by_tier(database: SqliteDatabase) -> None:
    services = database.service_catalog_repository().list_services()

    assert len(services) == 8
    tiers = [int(service.tier) for service in services]
    assert tiers == sorted(tiers)
    assert services[0].id == "svc-identity-service"
    assert services[0].criticality.value == "critical"
    assert services[2].depends_on == ("svc-ehr-core", "svc-identity-service")


def test_get_service_returns_none_when_missing(database: SqliteDatabase) -> None:
    catalog = database.service_catalog_repository()

    assert catalog.get_service("svc-ehr-core") is not None
    assert catalog.get_service("svc-unknown") is None


def test_default_incident_order_is_newest_first(database: SqliteDatabase) -> None:
    page = database.incident_repository().list_incidents(IncidentQuery(), limit=20, offset=0)

    assert page.total == 4
    assert tuple(incident.id for incident in page.items) == _INCIDENT_IDS
    assert [len(incident.evidence) for incident in page.items] == [6, 3, 3, 2]


def test_severity_and_status_filters(database: SqliteDatabase) -> None:
    incidents = database.incident_repository()

    critical = incidents.list_incidents(
        IncidentQuery(severity=Severity.CRITICAL), limit=20, offset=0
    )
    resolved = incidents.list_incidents(
        IncidentQuery(status=IncidentStatus.RESOLVED), limit=20, offset=0
    )
    combined = incidents.list_incidents(
        IncidentQuery(severity=Severity.HIGH, status=IncidentStatus.MITIGATED),
        limit=20,
        offset=0,
    )

    assert tuple(item.id for item in critical.items) == ("inc-2026-0001",)
    assert tuple(item.id for item in resolved.items) == ("inc-2026-0003", "inc-2026-0004")
    assert tuple(item.id for item in combined.items) == ("inc-2026-0002",)


@pytest.mark.parametrize("search", ["GATEWAY", "gateway", "gate", "inc-2026-0001"])
def test_search_is_case_insensitive(database: SqliteDatabase, search: str) -> None:
    page = database.incident_repository().list_incidents(
        IncidentQuery(search=search), limit=20, offset=0
    )

    assert tuple(item.id for item in page.items) == ("inc-2026-0001",)


def test_blank_search_is_ignored(database: SqliteDatabase) -> None:
    page = database.incident_repository().list_incidents(
        IncidentQuery(search="   "), limit=20, offset=0
    )

    assert page.total == 4


def test_pagination_reports_total_and_offset(database: SqliteDatabase) -> None:
    incidents = database.incident_repository()

    page = incidents.list_incidents(IncidentQuery(), limit=2, offset=2)
    empty = incidents.list_incidents(IncidentQuery(), limit=2, offset=99)

    assert page.total == 4
    assert page.limit == 2
    assert page.offset == 2
    assert tuple(item.id for item in page.items) == _INCIDENT_IDS[2:]
    assert empty.total == 4
    assert empty.items == ()


def test_get_incident_includes_ordered_evidence(database: SqliteDatabase) -> None:
    incidents = database.incident_repository()

    incident = incidents.get_incident("inc-2026-0001")

    assert incident is not None
    assert len(incident.evidence) == 6
    observed = [item.observed_at for item in incident.evidence]
    assert observed == sorted(observed)
    assert incidents.get_incident("inc-unknown") is None


def test_corrupt_json_is_rejected(database: SqliteDatabase) -> None:
    with sqlite3.connect(database.path) as connection:
        connection.execute(
            "UPDATE services SET depends_on = ? WHERE id = ?",
            ("{}", "svc-ehr-core"),
        )

    with pytest.raises(ValueError, match="not a list"):
        database.service_catalog_repository().list_services()

    with sqlite3.connect(database.path) as connection:
        connection.execute(
            "UPDATE services SET depends_on = ? WHERE id = ?",
            ("[1]", "svc-ehr-core"),
        )

    with pytest.raises(ValueError, match="non-string"):
        database.service_catalog_repository().list_services()
