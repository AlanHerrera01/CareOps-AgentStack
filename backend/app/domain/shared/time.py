"""Value-object helpers shared by domain entities."""

from datetime import UTC, datetime

from app.domain.errors import InvariantViolation


def utc_now() -> datetime:
    """Return the current time as an aware UTC datetime."""
    return datetime.now(tz=UTC)


def require_non_empty(value: str, field_name: str) -> None:
    """Reject empty or whitespace-only strings."""
    if not value.strip():
        raise InvariantViolation(
            f"{field_name}.required",
            f"{field_name} must not be empty.",
        )


def require_aware(value: datetime, field_name: str) -> None:
    """Reject naive datetimes so persistence stays unambiguous."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise InvariantViolation(
            f"{field_name}.timezone",
            f"{field_name} must be timezone-aware.",
        )
