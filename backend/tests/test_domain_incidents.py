"""Domain invariant tests for the synthetic incident model."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import cast

import pytest

from app.domain.errors import DomainValidationError
from app.domain.incidents.models import (
    Criticality,
    Evidence,
    EvidenceKind,
    EvidenceSource,
    Incident,
    IncidentStatus,
    ServiceNode,
    ServiceTier,
    Severity,
)

_NOW = datetime(2026, 2, 11, 8, 0, tzinfo=UTC)


def _service() -> ServiceNode:
    return ServiceNode(
        id="svc-core",
        name="Core",
        tier=ServiceTier.CORE,
        criticality=Criticality.CRITICAL,
        description="Synthetic service.",
        depends_on=("svc-other",),
    )


def _evidence(evidence_id: str = "ev-1") -> Evidence:
    return Evidence(
        id=evidence_id,
        observed_at=_NOW,
        source=EvidenceSource.LOGS,
        kind=EvidenceKind.SYMPTOM,
        summary="Synthetic symptom",
        detail="Synthetic detail",
        confidence=0.8,
    )


def _incident(**overrides: object) -> Incident:
    values: dict[str, object] = {
        "id": "inc-2026-0001",
        "code": "INC-2026-0001",
        "title": "Synthetic incident",
        "summary": "Synthetic summary",
        "severity": Severity.HIGH,
        "status": IncidentStatus.OPEN,
        "started_at": _NOW,
        "detected_at": _NOW + timedelta(minutes=5),
        "owner": "Synthetic Team",
        "affected_service_ids": ("svc-core",),
        "evidence": (_evidence(),),
    }
    values.update(overrides)
    return Incident(**values)  # type: ignore[arg-type]


def test_service_accepts_valid_definition() -> None:
    service = _service()

    assert service.id == "svc-core"
    assert service.tier is ServiceTier.CORE


@pytest.mark.parametrize("service_id", ["EHR", "ab", "1bad", "svc_underscore", "svc core"])
def test_service_rejects_invalid_id(service_id: str) -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), id=service_id)


def test_service_rejects_blank_text_fields() -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), name="   ")
    with pytest.raises(DomainValidationError):
        replace(_service(), description="   ")


def test_service_rejects_invalid_tier_type() -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), tier=cast(ServiceTier, 4))


def test_service_rejects_invalid_criticality_type() -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), criticality=cast(Criticality, "urgent"))


def test_service_rejects_self_dependency() -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), depends_on=("svc-core",))


def test_service_rejects_duplicate_dependencies() -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), depends_on=("svc-other", "svc-other"))


def test_service_rejects_invalid_dependency_id() -> None:
    with pytest.raises(DomainValidationError):
        replace(_service(), depends_on=("Bad Dependency",))


def test_evidence_accepts_valid_definition() -> None:
    evidence = _evidence()

    assert evidence.source is EvidenceSource.LOGS
    assert evidence.confidence == 0.8


def test_evidence_rejects_blank_ids_and_text() -> None:
    with pytest.raises(DomainValidationError):
        replace(_evidence(), id="   ")
    with pytest.raises(DomainValidationError):
        replace(_evidence(), summary="   ")
    with pytest.raises(DomainValidationError):
        replace(_evidence(), detail="   ")


def test_evidence_rejects_naive_timestamp() -> None:
    with pytest.raises(DomainValidationError):
        replace(_evidence(), observed_at=datetime(2026, 2, 11, 8, 0))  # noqa: DTZ001


def test_evidence_rejects_invalid_source_and_kind() -> None:
    with pytest.raises(DomainValidationError):
        replace(_evidence(), source=cast(EvidenceSource, "manual"))
    with pytest.raises(DomainValidationError):
        replace(_evidence(), kind=cast(EvidenceKind, "guess"))


@pytest.mark.parametrize("confidence", [-0.01, 1.01])
def test_evidence_rejects_out_of_range_confidence(confidence: float) -> None:
    with pytest.raises(DomainValidationError):
        replace(_evidence(), confidence=confidence)


def test_incident_accepts_valid_definition() -> None:
    incident = _incident()

    assert incident.code == "INC-2026-0001"
    assert incident.severity is Severity.HIGH


@pytest.mark.parametrize("code", ["INC-26-0001", "inc-2026-0001", "INC-2026-1"])
def test_incident_rejects_invalid_code(code: str) -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), code=code)


def test_incident_rejects_blank_text_fields() -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), title="   ")
    with pytest.raises(DomainValidationError):
        replace(_incident(), summary="   ")
    with pytest.raises(DomainValidationError):
        replace(_incident(), owner="   ")
    with pytest.raises(DomainValidationError):
        replace(_incident(), id="   ")


def test_incident_rejects_invalid_severity_and_status() -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), severity=cast(Severity, "urgent"))
    with pytest.raises(DomainValidationError):
        replace(_incident(), status=cast(IncidentStatus, "paused"))


def test_incident_rejects_detection_before_start() -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), detected_at=_NOW - timedelta(minutes=1))


def test_incident_requires_unique_affected_services() -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), affected_service_ids=())
    with pytest.raises(DomainValidationError):
        replace(_incident(), affected_service_ids=("svc-core", "svc-core"))


def test_incident_rejects_invalid_affected_service_id() -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), affected_service_ids=("Bad Service",))


def test_incident_rejects_duplicate_evidence_ids() -> None:
    with pytest.raises(DomainValidationError):
        replace(_incident(), evidence=(_evidence("ev-1"), _evidence("ev-1")))


def test_incident_orders_evidence_chronologically() -> None:
    later = replace(_evidence("ev-later"), observed_at=_NOW + timedelta(minutes=10))
    earlier = replace(_evidence("ev-earlier"), observed_at=_NOW - timedelta(minutes=10))

    incident = _incident(evidence=(later, earlier))

    assert [item.id for item in incident.evidence] == ["ev-earlier", "ev-later"]
