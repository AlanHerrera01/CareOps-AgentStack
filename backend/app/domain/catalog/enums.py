"""Catalog enumerations shared by the domain and its adapters."""

from enum import StrEnum


class ServiceKind(StrEnum):
    """Kind of synthetic service in the clinical estate."""

    EHR = "ehr"
    LIS = "lis"
    PACS = "pacs"
    PHARMACY = "pharmacy"
    IDENTITY = "identity"
    NETWORK = "network"
    INTEGRATION = "integration"
    DATABASE = "database"
    OTHER = "other"


class ServiceTier(StrEnum):
    """Business criticality of a synthetic service."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ServiceStatus(StrEnum):
    """Current health of a synthetic service."""

    OPERATIONAL = "operational"
    DEGRADED = "degraded"
    PARTIAL_OUTAGE = "partial_outage"
    MAJOR_OUTAGE = "major_outage"


class DependencyKind(StrEnum):
    """How one synthetic service depends on another."""

    SYNC = "sync"
    ASYNC = "async"
    DATA = "data"
    NETWORK = "network"


class WorkflowCategory(StrEnum):
    """Operational category of a synthetic clinical or administrative workflow."""

    CLINICAL = "clinical"
    ADMINISTRATIVE = "administrative"
    DIAGNOSTIC = "diagnostic"
    PHARMACY = "pharmacy"
    ACCESS = "access"


class Criticality(StrEnum):
    """Operational criticality of a synthetic workflow."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
