"""Domain-level errors shared by every bounded context."""


class DomainError(Exception):
    """Base class for violations of domain rules."""

    code = "domain_error"


class InvariantViolation(DomainError):
    """Raised when an entity or value object would violate an invariant."""

    code = "invariant_violation"

    def __init__(self, rule: str, message: str) -> None:
        super().__init__(message)
        self.rule = rule
