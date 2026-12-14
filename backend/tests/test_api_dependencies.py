"""Tests for API dependency composition."""

from types import SimpleNamespace
from typing import cast

import pytest
from fastapi import Request

from app.composition import get_database


def test_get_database_requires_startup_handle() -> None:
    request = cast(
        Request,
        SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace())),
    )

    with pytest.raises(RuntimeError, match="not initialized"):
        get_database(request)
