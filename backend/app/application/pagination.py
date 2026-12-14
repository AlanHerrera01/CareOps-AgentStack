"""Opaque cursor pagination shared by read-only use cases."""

import base64
import binascii
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from app.application.errors import InvalidCursor, InvalidRequest

DEFAULT_LIMIT = 20
MAX_LIMIT = 100
_CURSOR_VERSION = 1


@dataclass(frozen=True, slots=True)
class Page[T]:
    """A single page of results plus the cursor for the next page."""

    items: tuple[T, ...]
    next_cursor: str | None = None


def validate_limit(limit: int) -> int:
    """Reject limits outside the public contract before touching storage."""
    if not 1 <= limit <= MAX_LIMIT:
        raise InvalidRequest(f"limit must be between 1 and {MAX_LIMIT}.")
    return limit


def encode_cursor(values: Mapping[str, str]) -> str:
    """Encode sort keys into an opaque, URL-safe cursor."""
    payload = {"v": _CURSOR_VERSION, **values}
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_cursor(cursor: str, *, keys: frozenset[str]) -> dict[str, str]:
    """Decode a cursor and verify that it carries exactly the expected keys."""
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        raw = base64.b64decode(padded.encode("ascii"), altchars=b"-_", validate=True)
        payload = json.loads(raw)
    except (binascii.Error, UnicodeError, ValueError) as exc:
        raise InvalidCursor("The pagination cursor is invalid.") from exc

    if not isinstance(payload, dict) or payload.get("v") != _CURSOR_VERSION:
        raise InvalidCursor("The pagination cursor is invalid.")

    values = {key: value for key, value in payload.items() if key != "v"}
    if set(values) != keys or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in values.items()
    ):
        raise InvalidCursor("The pagination cursor is invalid.")
    return values


def paginate[T](
    items: Sequence[T],
    *,
    limit: int,
    after: Callable[[T], bool] | None,
    cursor_for: Callable[[T], str],
) -> Page[T]:
    """Return at most ``limit`` items after an optional cursor position."""
    candidates = [item for item in items if after is None or after(item)]
    visible = tuple(candidates[:limit])
    has_more = len(candidates) > limit
    next_cursor = cursor_for(visible[-1]) if has_more and visible else None
    return Page(items=visible, next_cursor=next_cursor)
