"""Invariant tests for incident entities."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import pytest

from app.domain.errors import InvariantViolation
from app.domain.incidents import (
    AddedBy,
    Incident,
    IncidentImpact,
    IncidentService,
    IncidentSeverity,
    IncidentStatus,
)

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def _replace_incident(incident: Incident, **changes: Any) -> Incident:
    return replace(incident, **changes)


def _incident() -> Incident:
    return Incident(
        id=UUID(int=1),
        title="Medication order latency",
        description="Synthetic medication order interface degradation.",
        severity=IncidentSeverity.SEV2,
        reported_by="Synthetic Operator",
        detected_at=NOW,
        started_at=NOW + timedelta(minutes=1),
    )


def test_incident_defaults_to_open_and_synthetic() -> None:
    incident = _incident()

    assert incident.status is IncidentStatus.OPEN
    assert incident.synthetic is True
    assert incident.resolved_at is None


@pytest.mark.parametrize("field_name", ["title", "description", "reported_by"])
def test_incident_rejects_empty_text(field_name: str) -> None:
    with pytest.raises(InvariantViolation, match="must not be empty"):
        _replace_incident(_incident(), **{field_name: "  "})


@pytest.mark.parametrize(
    "field_name",
    ["detected_at", "started_at", "created_at", "updated_at"],
)
def test_incident_rejects_naive_timestamps(field_name: str) -> None:
    with pytest.raises(InvariantViolation, match="timezone-aware"):
        _replace_incident(
            _incident(),
            **{field_name: datetime(2026, 1, 1)},  # noqa: DTZ001 - naive on purpose
        )


def test_incident_rejects_naive_resolution_timestamp() -> None:
    with pytest.raises(InvariantViolation, match="timezone-aware"):
        _replace_incident(
            _incident(),
            status=IncidentStatus.RESOLVED,
            resolved_at=datetime(2026, 1, 1, 13, 0),  # noqa: DTZ001 - naive on purpose
        )


def test_incident_rejects_non_synthetic_records() -> None:
    with pytest.raises(InvariantViolation, match="must be synthetic"):
        replace(_incident(), synthetic=False)


def test_incident_rejects_start_before_detection() -> None:
    with pytest.raises(InvariantViolation, match="before it is detected"):
        replace(_incident(), started_at=NOW - timedelta(minutes=1))


def test_incident_rejects_resolution_timestamp_without_resolved_status() -> None:
    with pytest.raises(InvariantViolation, match="only valid when the incident is resolved"):
        replace(_incident(), resolved_at=NOW + timedelta(hours=1))


def test_incident_rejects_resolved_status_without_timestamp() -> None:
    with pytest.raises(InvariantViolation, match="requires resolved_at"):
        replace(_incident(), status=IncidentStatus.RESOLVED)


def test_incident_accepts_resolved_status_with_timestamp() -> None:
    incident = replace(
        _incident(),
        status=IncidentStatus.RESOLVED,
        resolved_at=NOW + timedelta(hours=1),
    )

    assert incident.status is IncidentStatus.RESOLVED
    assert incident.resolved_at == NOW + timedelta(hours=1)


def test_incident_service_links_incident_and_service() -> None:
    link = IncidentService(
        incident_id=UUID(int=1),
        service_id=UUID(int=2),
        impact=IncidentImpact.DIRECT,
        added_by=AddedBy.OPERATOR,
    )

    assert link.impact is IncidentImpact.DIRECT
    assert link.added_by is AddedBy.OPERATOR
    assert link.created_at.tzinfo is not None


def test_incident_service_rejects_naive_timestamp() -> None:
    with pytest.raises(InvariantViolation, match="timezone-aware"):
        IncidentService(
            incident_id=UUID(int=1),
            service_id=UUID(int=2),
            impact=IncidentImpact.DIRECT,
            added_by=AddedBy.OPERATOR,
            created_at=datetime(2026, 1, 1),  # noqa: DTZ001 - naive on purpose
        )
