"""Global exception handlers with a safe, stable error envelope."""

import logging
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.application.errors import ApplicationError
from app.core.logging import current_request_id
from app.presentation.schemas.errors import ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)

_STATUS_CODES = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    415: "unsupported_media_type",
    422: "validation_error",
    429: "rate_limited",
}


def _error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        error=ErrorDetail(
            code=code,
            message=message,
            request_id=current_request_id(),
            details=details,
        )
    )
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(exclude_none=True),
        headers=headers,
    )


async def application_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Render expected application failures without leaking internals."""
    if not isinstance(exc, ApplicationError):
        return await unhandled_exception_handler(request, exc)
    return _error_response(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        details=exc.details,
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Normalize Starlette/FastAPI HTTP errors into the project envelope."""
    if not isinstance(exc, StarletteHTTPException):
        return await unhandled_exception_handler(request, exc)
    code = _STATUS_CODES.get(exc.status_code, "http_error")
    if isinstance(exc.detail, str) and 400 <= exc.status_code < 500:
        message = exc.detail
    else:
        message = "The request could not be completed."
    return _error_response(
        status_code=exc.status_code,
        code=code,
        message=message,
        headers=dict(exc.headers or {}),
    )


async def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return field-level validation details without echo of input values."""
    if not isinstance(exc, RequestValidationError):
        return await unhandled_exception_handler(request, exc)
    details: list[dict[str, Any]] = [
        {
            "location": [str(part) for part in error.get("loc", ())],
            "message": str(error.get("msg", "Invalid value.")),
            "type": str(error.get("type", "value_error")),
        }
        for error in exc.errors()
    ]
    return _error_response(
        status_code=422,
        code="validation_error",
        message="One or more request fields are invalid.",
        details=details,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Log unexpected failures and return a generic envelope."""
    logger.exception("unhandled_exception", exc_info=exc)
    return _error_response(
        status_code=500,
        code="internal_error",
        message="An unexpected error occurred.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register handlers for expected and unexpected failures."""
    app.add_exception_handler(ApplicationError, cast(Any, application_error_handler))
    app.add_exception_handler(StarletteHTTPException, cast(Any, http_exception_handler))
    app.add_exception_handler(RequestValidationError, cast(Any, validation_exception_handler))
    app.add_exception_handler(Exception, cast(Any, unhandled_exception_handler))
