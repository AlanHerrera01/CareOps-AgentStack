"""SQLAlchemy implementation of the catalog repository port."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.catalog import (
    Service,
    ServiceDependency,
    ServiceKind,
    ServiceStatus,
    ServiceTier,
    Workflow,
)
from app.domain.catalog.enums import Criticality, DependencyKind, WorkflowCategory
from app.infrastructure.database.models import (
    ServiceDependencyRow,
    ServiceRow,
    WorkflowRow,
    WorkflowServiceRow,
)


class SqlAlchemyCatalogRepository:
    """Read-only catalog access backed by SQLite."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_service(self, service_id: UUID) -> Service | None:
        row = self._session.get(ServiceRow, str(service_id))
        return None if row is None else _to_service(row)

    def list_services(
        self,
        *,
        tier: ServiceTier | None = None,
        kind: ServiceKind | None = None,
        status: ServiceStatus | None = None,
    ) -> Sequence[Service]:
        statement = select(ServiceRow).order_by(ServiceRow.name)
        if tier is not None:
            statement = statement.where(ServiceRow.tier == tier.value)
        if kind is not None:
            statement = statement.where(ServiceRow.kind == kind.value)
        if status is not None:
            statement = statement.where(ServiceRow.status == status.value)
        return tuple(_to_service(row) for row in self._session.scalars(statement))

    def list_dependencies(self) -> Sequence[ServiceDependency]:
        statement = select(ServiceDependencyRow).order_by(
            ServiceDependencyRow.source_service_id,
            ServiceDependencyRow.target_service_id,
        )
        return tuple(_to_dependency(row) for row in self._session.scalars(statement))

    def dependencies_for(self, service_id: UUID) -> Sequence[ServiceDependency]:
        statement = (
            select(ServiceDependencyRow)
            .where(ServiceDependencyRow.source_service_id == str(service_id))
            .order_by(ServiceDependencyRow.target_service_id)
        )
        return tuple(_to_dependency(row) for row in self._session.scalars(statement))

    def get_workflow(self, workflow_id: UUID) -> Workflow | None:
        row = self._session.get(WorkflowRow, str(workflow_id))
        if row is None:
            return None
        service_ids = self._workflow_service_ids([row.id])
        return _to_workflow(row, service_ids.get(row.id, ()))

    def list_workflows(self) -> Sequence[Workflow]:
        rows = tuple(self._session.scalars(select(WorkflowRow).order_by(WorkflowRow.name)))
        service_ids = self._workflow_service_ids([row.id for row in rows])
        return tuple(_to_workflow(row, service_ids.get(row.id, ())) for row in rows)

    def _workflow_service_ids(
        self,
        workflow_ids: Sequence[str],
    ) -> dict[str, tuple[UUID, ...]]:
        if not workflow_ids:
            return {}
        statement = (
            select(WorkflowServiceRow)
            .where(WorkflowServiceRow.workflow_id.in_(workflow_ids))
            .order_by(WorkflowServiceRow.workflow_id, WorkflowServiceRow.position)
        )
        grouped: dict[str, list[UUID]] = {}
        for link in self._session.scalars(statement):
            grouped.setdefault(link.workflow_id, []).append(UUID(link.service_id))
        return {workflow_id: tuple(ids) for workflow_id, ids in grouped.items()}


def _to_service(row: ServiceRow) -> Service:
    return Service(
        id=UUID(row.id),
        name=row.name,
        kind=ServiceKind(row.kind),
        tier=ServiceTier(row.tier),
        owner_team=row.owner_team,
        status=ServiceStatus(row.status),
        synthetic=row.synthetic,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_dependency(row: ServiceDependencyRow) -> ServiceDependency:
    return ServiceDependency(
        id=UUID(row.id),
        source_service_id=UUID(row.source_service_id),
        target_service_id=UUID(row.target_service_id),
        kind=DependencyKind(row.kind),
        critical=row.critical,
        description=row.description,
    )


def _to_workflow(row: WorkflowRow, service_ids: Sequence[UUID]) -> Workflow:
    return Workflow(
        id=UUID(row.id),
        name=row.name,
        category=WorkflowCategory(row.category),
        criticality=Criticality(row.criticality),
        service_ids=tuple(service_ids),
    )
