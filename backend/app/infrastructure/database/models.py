"""SQLAlchemy mappings for the synthetic CareOps AI database."""

from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.engine import Dialect
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class UtcDateTime(TypeDecorator[datetime]):
    """Persist datetimes as naive UTC and restore timezone awareness on read."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("UtcDateTime requires a timezone-aware datetime.")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class Base(DeclarativeBase):
    """Declarative base with deterministic constraint names."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class ServiceRow(Base):
    """Persisted synthetic service."""

    __tablename__ = "services"
    __table_args__ = (
        CheckConstraint("synthetic = 1", name="synthetic_required"),
        Index("ix_services_tier", "tier"),
        Index("ix_services_kind", "kind"),
        Index("ix_services_status", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    tier: Mapped[str] = mapped_column(String(16), nullable=False)
    owner_team: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class ServiceDependencyRow(Base):
    """Persisted dependency edge between two synthetic services."""

    __tablename__ = "service_dependencies"
    __table_args__ = (
        CheckConstraint("source_service_id <> target_service_id", name="no_self_edge"),
        UniqueConstraint(
            "source_service_id",
            "target_service_id",
            "kind",
            name="uq_service_dependencies_edge",
        ),
        Index("ix_service_dependencies_source", "source_service_id"),
        Index("ix_service_dependencies_target", "target_service_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    source_service_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("services.id"), nullable=False
    )
    target_service_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("services.id"), nullable=False
    )
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    critical: Mapped[bool] = mapped_column(Boolean, nullable=False)
    description: Mapped[str] = mapped_column(String(240), nullable=False)


class WorkflowRow(Base):
    """Persisted synthetic operational workflow."""

    __tablename__ = "workflows"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(String(24), nullable=False)
    criticality: Mapped[str] = mapped_column(String(16), nullable=False)


class WorkflowServiceRow(Base):
    """Ordered many-to-many link between workflows and services."""

    __tablename__ = "workflow_services"
    __table_args__ = (
        CheckConstraint("position >= 0", name="non_negative_position"),
        UniqueConstraint("workflow_id", "position", name="uq_workflow_services_position"),
        Index("ix_workflow_services_service", "service_id"),
    )

    workflow_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("workflows.id"), primary_key=True
    )
    service_id: Mapped[str] = mapped_column(String(36), ForeignKey("services.id"), primary_key=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False)


class IncidentRow(Base):
    """Persisted synthetic incident."""

    __tablename__ = "incidents"
    __table_args__ = (
        CheckConstraint("synthetic = 1", name="synthetic_required"),
        CheckConstraint(
            "(status = 'resolved' AND resolved_at IS NOT NULL) "
            "OR (status <> 'resolved' AND resolved_at IS NULL)",
            name="resolved_timestamp_consistency",
        ),
        Index("ix_incidents_status", "status"),
        Index("ix_incidents_detected_at", "detected_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(8), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    reported_by: Mapped[str] = mapped_column(String(120), nullable=False)
    detected_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    started_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)
    synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class IncidentServiceRow(Base):
    """Association between an incident and an affected service."""

    __tablename__ = "incident_services"
    __table_args__ = (Index("ix_incident_services_service", "service_id"),)

    incident_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("incidents.id"), primary_key=True
    )
    service_id: Mapped[str] = mapped_column(String(36), ForeignKey("services.id"), primary_key=True)
    impact: Mapped[str] = mapped_column(String(16), nullable=False)
    added_by: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
