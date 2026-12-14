"""Framework-free domain errors."""


class DomainError(Exception):
    """Base class for domain rule violations."""


class DomainValidationError(DomainError, ValueError):
    """An entity or value object received invalid data."""
