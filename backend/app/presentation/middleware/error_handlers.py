"""Global exception handlers for the HTTP API."""

import logging
from typing import cast

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.application.errors import ApplicationError
from app.presentation.schemas.errors import ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)


def _error_response(status_code: int, code: str, message: str) -> JSONResponse:
    payload = ErrorResponse(error=ErrorDetail(code=code, message=message))
    return JSONResponse(status_code=status_code, content=payload.model_dump())


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Log unexpected failures and return a safe error envelope."""
    logger.error(
        "unhandled_exception",
        extra={"method": request.method, "path": request.url.path},
        exc_info=exc,
    )
    return _error_response(500, "internal_error", "An unexpected error occurred.")


async def application_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Translate expected application failures without leaking internals."""
    error = cast(ApplicationError, exc)
    logger.info(
        "application_error",
        extra={
            "method": request.method,
            "path": request.url.path,
            "code": error.code,
        },
    )
    return _error_response(error.status_code, error.code, error.message)


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return the public validation envelope instead of FastAPI's default body."""
    validation_error = cast(RequestValidationError, exc)
    logger.info(
        "request_validation_failed",
        extra={
            "method": request.method,
            "path": request.url.path,
            "error_count": len(validation_error.errors()),
        },
    )
    return _error_response(422, "validation_error", "The request is invalid.")


async def http_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Normalize routing and method errors into the public envelope."""
    http_error = cast(StarletteHTTPException, exc)
    if http_error.status_code == 404:
        return _error_response(404, "not_found", "The requested resource does not exist.")
    if http_error.status_code == 405:
        return _error_response(405, "invalid_request", "The HTTP method is not allowed.")
    return _error_response(http_error.status_code, "http_error", "The request was rejected.")


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global exception handlers to the application."""
    app.add_exception_handler(ApplicationError, application_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
