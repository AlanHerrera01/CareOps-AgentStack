"""Tests for opaque cursor pagination helpers."""

import base64
import json

import pytest

from app.application.errors import InvalidCursor, InvalidRequest
from app.application.pagination import (
    MAX_LIMIT,
    decode_cursor,
    encode_cursor,
    paginate,
    validate_limit,
)

KEYS = frozenset({"name", "id"})


def _raw_cursor(payload: object) -> str:
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def test_cursor_round_trip() -> None:
    cursor = encode_cursor({"name": "Synthetic EHR API", "id": "abc"})

    assert decode_cursor(cursor, keys=KEYS) == {
        "name": "Synthetic EHR API",
        "id": "abc",
    }
    assert "=" not in cursor


@pytest.mark.parametrize("limit", [1, 20, MAX_LIMIT])
def test_validate_limit_accepts_contract_range(limit: int) -> None:
    assert validate_limit(limit) == limit


@pytest.mark.parametrize("limit", [0, -1, MAX_LIMIT + 1])
def test_validate_limit_rejects_values_outside_contract(limit: int) -> None:
    with pytest.raises(InvalidRequest):
        validate_limit(limit)


@pytest.mark.parametrize(
    "cursor",
    [
        "",
        "not-base64!",
        "é",
        base64.urlsafe_b64encode(b"not-json").decode("ascii").rstrip("="),
        _raw_cursor([1, 2, 3]),
        _raw_cursor({"v": 99, "name": "x", "id": "y"}),
        _raw_cursor({"v": 1, "name": "x"}),
        _raw_cursor({"v": 1, "name": "x", "id": 7}),
    ],
)
def test_decode_cursor_rejects_malformed_payloads(cursor: str) -> None:
    with pytest.raises(InvalidCursor):
        decode_cursor(cursor, keys=KEYS)


def test_paginate_returns_cursor_only_when_more_items_exist() -> None:
    items = ("alpha", "beta", "gamma", "delta")

    first = paginate(
        items,
        limit=2,
        after=None,
        cursor_for=lambda item: item.upper(),
    )
    second = paginate(
        items,
        limit=2,
        after=lambda item: item > "beta",
        cursor_for=lambda item: item.upper(),
    )
    last = paginate(
        items,
        limit=4,
        after=None,
        cursor_for=lambda item: item.upper(),
    )
    empty = paginate((), limit=2, after=None, cursor_for=lambda item: item)

    assert first.items == ("alpha", "beta")
    assert first.next_cursor == "BETA"
    assert second.items == ("gamma", "delta")
    assert second.next_cursor is None
    assert last.next_cursor is None
    assert empty.items == ()
    assert empty.next_cursor is None
