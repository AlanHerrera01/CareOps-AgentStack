"""Repository contract tests against the real SQLite schema."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.domain.catalog import ServiceKind, ServiceStatus, ServiceTier
from app.domain.incidents import (
    AddedBy,
    Incident,
    IncidentImpact,
    IncidentService,
    IncidentSeverity,
    IncidentStatus,
)
from app.infrastructure.catalog.seed import build_synthetic_catalog
from app.infrastructure.database.session import Database
from app.infrastructure.repositories.catalog import SqlAlchemyCatalogRepository
from app.infrastructure.repositories.incidents import SqlAlchemyIncidentRepository

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
DEFAULT_INCIDENT_ID = UUID(int=1)


def test_list_services_returns_all_services_ordered_by_name(seeded_database: Database) -> None:
    with seeded_database.session() as session:
        services = SqlAlchemyCatalogRepository(session).list_services()

    assert len(services) == 9
    assert [service.name for service in services] == sorted(service.name for service in services)


def test_list_services_applies_filters(seeded_database: Database) -> None:
    with seeded_database.session() as session:
        repository = SqlAlchemyCatalogRepository(session)
        critical = repository.list_services(tier=ServiceTier.CRITICAL)
        ehr_services = repository.list_services(kind=ServiceKind.EHR)
        unavailable = repository.list_services(status=ServiceStatus.MAJOR_OUTAGE)
        combined = repository.list_services(tier=ServiceTier.MEDIUM, kind=ServiceKind.EHR)

    assert len(critical) == 6
    assert all(service.tier is ServiceTier.CRITICAL for service in critical)
    assert [service.name for service in ehr_services] == ["Synthetic EHR API"]
    assert unavailable == ()
    assert combined == ()


def test_get_service_returns_match_or_none(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    expected = catalog.services[0]

    with seeded_database.session() as session:
        repository = SqlAlchemyCatalogRepository(session)
        found = repository.get_service(expected.id)
        missing = repository.get_service(UUID(int=999))

    assert found == expected
    assert missing is None


def test_list_dependencies_returns_every_edge(seeded_database: Database) -> None:
    with seeded_database.session() as session:
        dependencies = SqlAlchemyCatalogRepository(session).list_dependencies()

    assert len(dependencies) == 10


def test_dependencies_for_returns_outgoing_edges(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    ehr = next(service for service in catalog.services if service.name == "Synthetic EHR API")

    with seeded_database.session() as session:
        repository = SqlAlchemyCatalogRepository(session)
        dependencies = repository.dependencies_for(ehr.id)
        unknown = repository.dependencies_for(UUID(int=999))

    assert len(dependencies) == 3
    assert {dependency.source_service_id for dependency in dependencies} == {ehr.id}
    assert unknown == ()


def test_list_workflows_returns_ordered_service_links(seeded_database: Database) -> None:
    with seeded_database.session() as session:
        workflows = SqlAlchemyCatalogRepository(session).list_workflows()

    assert len(workflows) == 5
    assert [workflow.name for workflow in workflows] == sorted(
        workflow.name for workflow in workflows
    )
    medication = next(
        workflow for workflow in workflows if workflow.name == "Medication order processing"
    )
    assert len(medication.service_ids) == 4


def test_get_workflow_returns_match_or_none(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    expected = next(
        workflow for workflow in catalog.workflows if workflow.name == "Medication order processing"
    )

    with seeded_database.session() as session:
        repository = SqlAlchemyCatalogRepository(session)
        found = repository.get_workflow(expected.id)
        missing = repository.get_workflow(UUID(int=999))

    assert found == expected
    assert missing is None


def test_list_workflows_returns_empty_for_empty_catalog(database: Database) -> None:
    with database.session() as session:
        workflows = SqlAlchemyCatalogRepository(session).list_workflows()

    assert workflows == ()


def test_incident_repository_round_trip(seeded_database: Database) -> None:
    incident = _incident()

    with seeded_database.session_scope() as session:
        SqlAlchemyIncidentRepository(session).add(incident)

    with seeded_database.session() as session:
        found = SqlAlchemyIncidentRepository(session).get(incident.id)
        missing = SqlAlchemyIncidentRepository(session).get(UUID(int=999))

    assert found == incident
    assert missing is None


def test_incident_repository_lists_and_filters(seeded_database: Database) -> None:
    older = _incident(incident_id=UUID(int=1), detected_at=NOW)
    newer = _incident(
        incident_id=UUID(int=2),
        detected_at=NOW + timedelta(hours=1),
        severity=IncidentSeverity.SEV1,
        status=IncidentStatus.INVESTIGATING,
    )
    with seeded_database.session_scope() as session:
        repository = SqlAlchemyIncidentRepository(session)
        repository.add(older)
        repository.add(newer)

    with seeded_database.session() as session:
        repository = SqlAlchemyIncidentRepository(session)
        all_incidents = repository.list()
        open_incidents = repository.list(status=IncidentStatus.OPEN)
        severe = repository.list(severity=IncidentSeverity.SEV1)
        none = repository.list(
            status=IncidentStatus.OPEN,
            severity=IncidentSeverity.SEV1,
        )

    assert [incident.id for incident in all_incidents] == [newer.id, older.id]
    assert [incident.id for incident in open_incidents] == [older.id]
    assert [incident.id for incident in severe] == [newer.id]
    assert none == ()


def test_incident_repository_persists_resolution_details(seeded_database: Database) -> None:
    resolved_at = NOW + timedelta(hours=2)
    incident = _incident(
        status=IncidentStatus.RESOLVED,
        resolved_at=resolved_at,
    )

    with seeded_database.session_scope() as session:
        SqlAlchemyIncidentRepository(session).add(incident)

    with seeded_database.session() as session:
        found = SqlAlchemyIncidentRepository(session).get(incident.id)

    assert found is not None
    assert found.status is IncidentStatus.RESOLVED
    assert found.resolved_at == resolved_at


def test_incident_repository_links_affected_services(seeded_database: Database) -> None:
    catalog = build_synthetic_catalog()
    incident = _incident()
    service = catalog.services[0]
    link = IncidentService(
        incident_id=incident.id,
        service_id=service.id,
        impact=IncidentImpact.DIRECT,
        added_by=AddedBy.OPERATOR,
    )

    with seeded_database.session_scope() as session:
        repository = SqlAlchemyIncidentRepository(session)
        repository.add(incident)
        repository.add_affected_service(link)

    with seeded_database.session() as session:
        repository = SqlAlchemyIncidentRepository(session)
        links = repository.list_affected_services(incident.id)
        missing = repository.list_affected_services(UUID(int=999))

    assert links == (link,)
    assert missing == ()


def _incident(
    incident_id: UUID = DEFAULT_INCIDENT_ID,
    detected_at: datetime = NOW,
    severity: IncidentSeverity = IncidentSeverity.SEV2,
    status: IncidentStatus = IncidentStatus.OPEN,
    resolved_at: datetime | None = None,
) -> Incident:
    return Incident(
        id=incident_id,
        title="Medication order latency",
        description="Synthetic medication order interface degradation.",
        severity=severity,
        status=status,
        reported_by="Synthetic Operator",
        detected_at=detected_at,
        started_at=detected_at,
        resolved_at=resolved_at,
    )
