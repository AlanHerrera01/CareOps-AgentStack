"""Incident enumerations shared by the domain and its adapters."""

from enum import StrEnum


class IncidentSeverity(StrEnum):
    """Severity assigned to a synthetic incident."""

    SEV1 = "sev1"
    SEV2 = "sev2"
    SEV3 = "sev3"
    SEV4 = "sev4"


class IncidentStatus(StrEnum):
    """Lifecycle status of a synthetic incident."""

    OPEN = "open"
    INVESTIGATING = "investigating"
    MITIGATED = "mitigated"
    RESOLVED = "resolved"
    REOPENED = "reopened"
    CANCELLED = "cancelled"


class IncidentImpact(StrEnum):
    """How a service is related to an incident."""

    DIRECT = "direct"
    DOWNSTREAM = "downstream"
    SUSPECT = "suspect"


class AddedBy(StrEnum):
    """Actor that associated a service with an incident."""

    OPERATOR = "operator"
    AGENT = "agent"
