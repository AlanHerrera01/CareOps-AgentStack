"""Public error response contract."""

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Machine-readable and human-readable error information."""

    code: str = Field(description="Stable error code.")
    message: str = Field(description="Safe error message.")


class ErrorResponse(BaseModel):
    """Error envelope returned by the API."""

    error: ErrorDetail
