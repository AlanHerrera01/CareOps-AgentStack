"""Stable error response contract."""

from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Machine-readable error payload."""

    code: str = Field(description="Stable machine-readable error code.")
    message: str = Field(description="Safe human-readable message.")
    request_id: str | None = Field(default=None, description="Correlation identifier.")
    details: list[dict[str, Any]] | None = Field(
        default=None,
        description="Optional field-level validation details.",
    )


class ErrorResponse(BaseModel):
    """Error envelope returned by every API failure."""

    error: ErrorDetail
