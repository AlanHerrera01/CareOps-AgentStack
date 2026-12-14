"""Deterministic synthetic seed data for Phase 02.

Every service, incident, owner and timestamp is fabricated. The dataset is small
enough to inspect by hand and stable enough to assert on in tests.
"""

from datetime import UTC, datetime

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

SEED_VERSION = "2026-02-phase02-1"

SEED_SERVICES: tuple[ServiceNode, ...] = (
    ServiceNode(
        id="svc-ehr-core",
        name="Core EHR Platform",
        tier=ServiceTier.CORE,
        criticality=Criticality.CRITICAL,
        description="Longitudinal clinical record used by every care team.",
    ),
    ServiceNode(
        id="svc-identity-service",
        name="Clinical Identity Service",
        tier=ServiceTier.CORE,
        criticality=Criticality.CRITICAL,
        description="Authentication and token issuance for clinical applications.",
        depends_on=("svc-ehr-core",),
    ),
    ServiceNode(
        id="svc-integration-gateway",
        name="Integration Gateway",
        tier=ServiceTier.CORE,
        criticality=Criticality.CRITICAL,
        description="Mutual-TLS entry point for internal and partner interfaces.",
        depends_on=("svc-ehr-core", "svc-identity-service"),
    ),
    ServiceNode(
        id="svc-order-connector",
        name="Medication Order Connector",
        tier=ServiceTier.CORE,
        criticality=Criticality.CRITICAL,
        description="Routes medication orders from wards to pharmacy verification.",
        depends_on=("svc-integration-gateway",),
    ),
    ServiceNode(
        id="svc-pharmacy-verification",
        name="Pharmacy Verification Workflow",
        tier=ServiceTier.CLINICAL,
        criticality=Criticality.HIGH,
        description="Pharmacist review queue for medication orders.",
        depends_on=("svc-order-connector",),
    ),
    ServiceNode(
        id="svc-lab-results",
        name="Laboratory Results Interface",
        tier=ServiceTier.CLINICAL,
        criticality=Criticality.HIGH,
        description="Delivers laboratory results to ordering clinicians.",
        depends_on=("svc-integration-gateway",),
    ),
    ServiceNode(
        id="svc-audit-log",
        name="Audit Log Service",
        tier=ServiceTier.SUPPORT,
        criticality=Criticality.MEDIUM,
        description="Append-only record of operational and access events.",
    ),
    ServiceNode(
        id="svc-notifications",
        name="Notification Service",
        tier=ServiceTier.SUPPORT,
        criticality=Criticality.MEDIUM,
        description="Sends operational alerts and pharmacy notifications.",
        depends_on=("svc-integration-gateway",),
    ),
)

SEED_INCIDENTS: tuple[Incident, ...] = (
    Incident(
        id="inc-2026-0001",
        code="INC-2026-0001",
        title="Medication order queue growth after gateway certificate rotation",
        summary=(
            "The integration gateway rejected connector handshakes after a trust "
            "bundle rotation. Orders accumulated in the connector queue and pharmacy "
            "verification slowed down."
        ),
        severity=Severity.CRITICAL,
        status=IncidentStatus.INVESTIGATING,
        started_at=datetime(2026, 2, 11, 8, 12, tzinfo=UTC),
        detected_at=datetime(2026, 2, 11, 8, 18, tzinfo=UTC),
        owner="Integration On-Call",
        affected_service_ids=(
            "svc-integration-gateway",
            "svc-order-connector",
            "svc-pharmacy-verification",
        ),
        evidence=(
            Evidence(
                id="ev-2026-0001-01",
                observed_at=datetime(2026, 2, 11, 8, 4, tzinfo=UTC),
                source=EvidenceSource.CHANGES,
                kind=EvidenceKind.CHANGE,
                summary="Certificate rotation applied to the integration gateway",
                detail=(
                    "Change CHG-4471 replaced the gateway trust bundle with a new "
                    "issuer. No canary validation was recorded before rollout."
                ),
                confidence=0.95,
            ),
            Evidence(
                id="ev-2026-0001-02",
                observed_at=datetime(2026, 2, 11, 8, 14, tzinfo=UTC),
                source=EvidenceSource.LOGS,
                kind=EvidenceKind.SYMPTOM,
                summary="TLS handshake failures on the order connector",
                detail=(
                    "42 x509: certificate signed by unknown authority errors were "
                    "recorded in five minutes."
                ),
                confidence=0.9,
            ),
            Evidence(
                id="ev-2026-0001-03",
                observed_at=datetime(2026, 2, 11, 8, 20, tzinfo=UTC),
                source=EvidenceSource.METRICS,
                kind=EvidenceKind.METRIC,
                summary="Medication order queue depth rising",
                detail="Queue depth increased from 84 to 160 pending orders.",
                confidence=0.85,
            ),
            Evidence(
                id="ev-2026-0001-04",
                observed_at=datetime(2026, 2, 11, 8, 21, tzinfo=UTC),
                source=EvidenceSource.HEALTH,
                kind=EvidenceKind.PROBE,
                summary="Gateway readiness probe failing",
                detail="The readiness probe returned 503 for three consecutive attempts.",
                confidence=0.8,
            ),
            Evidence(
                id="ev-2026-0001-05",
                observed_at=datetime(2026, 2, 11, 8, 26, tzinfo=UTC),
                source=EvidenceSource.LOGS,
                kind=EvidenceKind.SYMPTOM,
                summary="Order connector retry loop",
                detail=(
                    "The connector retried the same batch six times with exponential "
                    "backoff and did not advance the queue."
                ),
                confidence=0.75,
            ),
            Evidence(
                id="ev-2026-0001-06",
                observed_at=datetime(2026, 2, 11, 8, 31, tzinfo=UTC),
                source=EvidenceSource.METRICS,
                kind=EvidenceKind.METRIC,
                summary="Pharmacy verification wait time above target",
                detail=(
                    "Median pharmacist verification wait reached 18 minutes against a "
                    "5 minute target."
                ),
                confidence=0.7,
            ),
        ),
    ),
    Incident(
        id="inc-2026-0002",
        code="INC-2026-0002",
        title="Laboratory result delays after identity token expiry",
        summary=(
            "A signing key rotation without overlap caused laboratory result calls to "
            "be rejected until the previous key was restored."
        ),
        severity=Severity.HIGH,
        status=IncidentStatus.MITIGATED,
        started_at=datetime(2026, 2, 9, 9, 40, tzinfo=UTC),
        detected_at=datetime(2026, 2, 9, 9, 47, tzinfo=UTC),
        owner="Identity Platform",
        affected_service_ids=("svc-identity-service", "svc-lab-results"),
        evidence=(
            Evidence(
                id="ev-2026-0002-01",
                observed_at=datetime(2026, 2, 9, 9, 38, tzinfo=UTC),
                source=EvidenceSource.CHANGES,
                kind=EvidenceKind.CHANGE,
                summary="Identity signing key rotated without overlap",
                detail=(
                    "The new signing key became active immediately and the previous "
                    "key was retired at the same instant."
                ),
                confidence=0.92,
            ),
            Evidence(
                id="ev-2026-0002-02",
                observed_at=datetime(2026, 2, 9, 9, 47, tzinfo=UTC),
                source=EvidenceSource.LOGS,
                kind=EvidenceKind.SYMPTOM,
                summary="Laboratory result calls rejected with expired token",
                detail="Token validation returned 401 for 18 consecutive result deliveries.",
                confidence=0.9,
            ),
            Evidence(
                id="ev-2026-0002-03",
                observed_at=datetime(2026, 2, 9, 9, 55, tzinfo=UTC),
                source=EvidenceSource.METRICS,
                kind=EvidenceKind.METRIC,
                summary="Laboratory result delivery backlog",
                detail="55 result messages remained queued after the failure window.",
                confidence=0.8,
            ),
        ),
    ),
    Incident(
        id="inc-2026-0003",
        code="INC-2026-0003",
        title="Audit log ingestion backlog after storage slowdown",
        summary=(
            "Storage write latency delayed audit ingestion. The retention job was "
            "tuned and the backlog drained without data loss."
        ),
        severity=Severity.MEDIUM,
        status=IncidentStatus.RESOLVED,
        started_at=datetime(2026, 2, 5, 12, 55, tzinfo=UTC),
        detected_at=datetime(2026, 2, 5, 13, 2, tzinfo=UTC),
        owner="Platform Reliability",
        affected_service_ids=("svc-audit-log",),
        evidence=(
            Evidence(
                id="ev-2026-0003-01",
                observed_at=datetime(2026, 2, 5, 13, 2, tzinfo=UTC),
                source=EvidenceSource.METRICS,
                kind=EvidenceKind.METRIC,
                summary="Audit ingestion lag reached twelve minutes",
                detail="The ingestion watermark fell twelve minutes behind real time.",
                confidence=0.85,
            ),
            Evidence(
                id="ev-2026-0003-02",
                observed_at=datetime(2026, 2, 5, 13, 10, tzinfo=UTC),
                source=EvidenceSource.LOGS,
                kind=EvidenceKind.SYMPTOM,
                summary="Audit writer timeouts during batch flush",
                detail="Nine write timeouts were recorded while flushing large batches.",
                confidence=0.8,
            ),
            Evidence(
                id="ev-2026-0003-03",
                observed_at=datetime(2026, 2, 5, 13, 40, tzinfo=UTC),
                source=EvidenceSource.CHANGES,
                kind=EvidenceKind.CHANGE,
                summary="Retention job batch size reduced",
                detail="The retention job batch size was reduced and the backlog drained.",
                confidence=0.75,
            ),
        ),
    ),
    Incident(
        id="inc-2026-0004",
        code="INC-2026-0004",
        title="Notification delivery failures for pharmacy alerts",
        summary=(
            "A notification worker exhausted its retry budget and stopped delivering "
            "pharmacy alerts. Restarting the worker restored delivery."
        ),
        severity=Severity.LOW,
        status=IncidentStatus.RESOLVED,
        started_at=datetime(2026, 1, 28, 7, 5, tzinfo=UTC),
        detected_at=datetime(2026, 1, 28, 7, 12, tzinfo=UTC),
        owner="Messaging Team",
        affected_service_ids=("svc-notifications", "svc-order-connector"),
        evidence=(
            Evidence(
                id="ev-2026-0004-01",
                observed_at=datetime(2026, 1, 28, 7, 12, tzinfo=UTC),
                source=EvidenceSource.LOGS,
                kind=EvidenceKind.SYMPTOM,
                summary="Notification worker retry budget exhausted",
                detail="The worker rejected 27 pharmacy alerts after five failed attempts each.",
                confidence=0.9,
            ),
            Evidence(
                id="ev-2026-0004-02",
                observed_at=datetime(2026, 1, 28, 7, 20, tzinfo=UTC),
                source=EvidenceSource.METRICS,
                kind=EvidenceKind.METRIC,
                summary="Pharmacy alert queue stopped draining",
                detail="The delivery queue held 31 messages for eight minutes.",
                confidence=0.85,
            ),
        ),
    ),
)
