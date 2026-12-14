"""Database-level constraint tests that back up domain invariants."""

from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.infrastructure.catalog.seed import build_synthetic_catalog
from app.infrastructure.database.session import Database

_TIMESTAMP = "2026-01-01 12:00:00.000000"


def test_service_names_are_unique(seeded_database: Database) -> None:
    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO services "
                "(id, name, kind, tier, owner_team, status, synthetic, created_at, updated_at) "
                "VALUES (:id, 'Synthetic EHR API', 'ehr', 'critical', 'Team', "
                "'operational', 1, :ts, :ts)"
            ),
            {"id": str(uuid4()), "ts": _TIMESTAMP},
        )


def test_dependency_cannot_reference_itself(seeded_database: Database) -> None:
    service_id = str(build_synthetic_catalog().services[0].id)

    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO service_dependencies "
                "(id, source_service_id, target_service_id, kind, critical, description) "
                "VALUES (:id, :service, :service, 'sync', 1, 'Self edge')"
            ),
            {"id": str(uuid4()), "service": service_id},
        )


def test_workflow_position_must_be_non_negative(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    workflow = next(
        item for item in catalog.workflows if item.name == "Medication order processing"
    )
    service = next(item for item in catalog.services if item.name == "Synthetic Core Database")

    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO workflow_services (workflow_id, service_id, position) "
                "VALUES (:workflow, :service, -1)"
            ),
            {"workflow": str(workflow.id), "service": str(service.id)},
        )


def test_workflow_positions_are_unique_per_workflow(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    workflow = next(
        item for item in catalog.workflows if item.name == "Medication order processing"
    )
    service = next(item for item in catalog.services if item.name == "Synthetic Core Database")

    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO workflow_services (workflow_id, service_id, position) "
                "VALUES (:workflow, :service, 0)"
            ),
            {"workflow": str(workflow.id), "service": str(service.id)},
        )


@pytest.mark.parametrize(
    ("status", "resolved_at"),
    [
        ("resolved", None),
        ("open", _TIMESTAMP),
    ],
)
def test_incident_resolution_timestamp_must_match_status(
    seeded_database: Database,
    status: str,
    resolved_at: str | None,
) -> None:
    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO incidents "
                "(id, title, description, severity, status, reported_by, detected_at, "
                "started_at, resolved_at, synthetic, created_at, updated_at) "
                "VALUES (:id, 'Title', 'Description', 'sev2', :status, 'Operator', "
                ":ts, :ts, :resolved_at, 1, :ts, :ts)"
            ),
            {
                "id": str(uuid4()),
                "status": status,
                "resolved_at": resolved_at,
                "ts": _TIMESTAMP,
            },
        )


def test_incident_services_reject_unknown_services(seeded_database: Database) -> None:
    incident_id = str(uuid4())
    with seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO incidents "
                "(id, title, description, severity, status, reported_by, detected_at, "
                "started_at, resolved_at, synthetic, created_at, updated_at) "
                "VALUES (:id, 'Title', 'Description', 'sev2', 'open', 'Operator', "
                ":ts, :ts, NULL, 1, :ts, :ts)"
            ),
            {"id": incident_id, "ts": _TIMESTAMP},
        )

    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO incident_services "
                "(incident_id, service_id, impact, added_by, created_at) "
                "VALUES (:incident, :service, 'direct', 'operator', :ts)"
            ),
            {
                "incident": incident_id,
                "service": str(uuid4()),
                "ts": _TIMESTAMP,
            },
        )


def test_workflow_names_are_unique(seeded_database: Database) -> None:
    with pytest.raises(IntegrityError), seeded_database.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO workflows (id, name, category, criticality) "
                "VALUES (:id, 'Medication order processing', 'pharmacy', 'critical')"
            ),
            {"id": str(uuid4())},
        )
