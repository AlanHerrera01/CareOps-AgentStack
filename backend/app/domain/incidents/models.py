"""Synthetic healthcare IT incident entities.

The domain is framework-free and owns the invariants that protect the read
model: stable identifiers, timezone-aware timestamps, bounded confidence and
chronologically ordered evidence.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum, StrEnum

from app.domain.errors import DomainValidationError

_SERVICE_ID_PATTERN = re.compile(r"^[a-z][a-z0-9-]{2,63}$")
_INCIDENT_CODE_PATTERN = re.compile(r"^INC-\d{4}-\d{4}$")


class ServiceTier(IntEnum):
    """Operational tier of a service, where 1 is the most critical."""

    CORE = 1
    CLINICAL = 2
    SUPPORT = 3


class Criticality(StrEnum):
    """Business criticality of a service."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Severity(StrEnum):
    """Operational severity of an incident."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IncidentStatus(StrEnum):
    """Lifecycle state of an incident."""

    OPEN = "open"
    INVESTIGATING = "investigating"
    MITIGATED = "mitigated"
    RESOLVED = "resolved"


class EvidenceSource(StrEnum):
    """System that produced an evidence record."""

    LOGS = "logs"
    METRICS = "metrics"
    CHANGES = "changes"
    HEALTH = "health"


class EvidenceKind(StrEnum):
    """Shape of the observation carried by an evidence record."""

    CHANGE = "change"
    SYMPTOM = "symptom"
    METRIC = "metric"
    PROBE = "probe"


def _require_text(value: str, field: str) -> None:
    if not value.strip():
        raise DomainValidationError(f"{field} must not be empty.")


def _require_aware(value: datetime, field: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise DomainValidationError(f"{field} must be timezone-aware.")


@dataclass(frozen=True, slots=True)
class ServiceNode:
    """One node in the synthetic clinical service catalog."""

    id: str
    name: str
    tier: ServiceTier
    criticality: Criticality
    description: str
    depends_on: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not _SERVICE_ID_PATTERN.fullmatch(self.id):
            raise DomainValidationError("service id must be a lowercase slug.")
        _require_text(self.name, "service name")
        _require_text(self.description, "service description")
        if not isinstance(self.tier, ServiceTier):
            raise DomainValidationError("service tier must be 1, 2 or 3.")
        if not isinstance(self.criticality, Criticality):
            raise DomainValidationError("service criticality is not valid.")
        if self.id in self.depends_on:
            raise DomainValidationError("a service cannot depend on itself.")
        if len(set(self.depends_on)) != len(self.depends_on):
            raise DomainValidationError("service dependencies must be unique.")
        for dependency in self.depends_on:
            if not _SERVICE_ID_PATTERN.fullmatch(dependency):
                raise DomainValidationError("dependency id must be a lowercase slug.")


@dataclass(frozen=True, slots=True)
class Evidence:
    """A timestamped observation linked to one incident."""

    id: str
    observed_at: datetime
    source: EvidenceSource
    kind: EvidenceKind
    summary: str
    detail: str
    confidence: float

    def __post_init__(self) -> None:
        _require_text(self.id, "evidence id")
        _require_aware(self.observed_at, "evidence timestamp")
        _require_text(self.summary, "evidence summary")
        _require_text(self.detail, "evidence detail")
        if not isinstance(self.source, EvidenceSource):
            raise DomainValidationError("evidence source is not valid.")
        if not isinstance(self.kind, EvidenceKind):
            raise DomainValidationError("evidence kind is not valid.")
        if not 0.0 <= self.confidence <= 1.0:
            raise DomainValidationError("evidence confidence must be between 0 and 1.")


@dataclass(frozen=True, slots=True)
class Incident:
    """Synthetic incident with its ordered evidence timeline."""

    id: str
    code: str
    title: str
    summary: str
    severity: Severity
    status: IncidentStatus
    started_at: datetime
    detected_at: datetime
    owner: str
    affected_service_ids: tuple[str, ...]
    evidence: tuple[Evidence, ...] = ()

    def __post_init__(self) -> None:
        _require_text(self.id, "incident id")
        if not _INCIDENT_CODE_PATTERN.fullmatch(self.code):
            raise DomainValidationError("incident code must match INC-YYYY-NNNN.")
        _require_text(self.title, "incident title")
        _require_text(self.summary, "incident summary")
        _require_text(self.owner, "incident owner")
        if not isinstance(self.severity, Severity):
            raise DomainValidationError("incident severity is not valid.")
        if not isinstance(self.status, IncidentStatus):
            raise DomainValidationError("incident status is not valid.")
        _require_aware(self.started_at, "incident start")
        _require_aware(self.detected_at, "incident detection")
        if self.detected_at < self.started_at:
            raise DomainValidationError("incident detection cannot precede the start.")
        if not self.affected_service_ids:
            raise DomainValidationError("an incident must affect at least one service.")
        if len(set(self.affected_service_ids)) != len(self.affected_service_ids):
            raise DomainValidationError("affected service ids must be unique.")
        for service_id in self.affected_service_ids:
            if not _SERVICE_ID_PATTERN.fullmatch(service_id):
                raise DomainValidationError("affected service id must be a lowercase slug.")
        evidence_ids = [item.id for item in self.evidence]
        if len(set(evidence_ids)) != len(evidence_ids):
            raise DomainValidationError("evidence ids must be unique within an incident.")
        ordered = tuple(sorted(self.evidence, key=lambda item: (item.observed_at, item.id)))
        if ordered != self.evidence:
            object.__setattr__(self, "evidence", ordered)
