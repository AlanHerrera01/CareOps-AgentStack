"""Structured JSON logging with request correlation and secret redaction."""

import json
import logging
import sys
from contextvars import ContextVar, Token
from datetime import UTC, datetime
from typing import Any

_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)

_RESERVED_RECORD_KEYS = frozenset(
    {
        "args",
        "asctime",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "module",
        "msecs",
        "message",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "stacklevel",
        "taskName",
        "thread",
        "threadName",
    }
)

_SENSITIVE_KEY_PARTS = (
    "api_key",
    "apikey",
    "authorization",
    "cookie",
    "password",
    "secret",
    "token",
)

_REDACTED = "[REDACTED]"
_MAX_REDACTION_DEPTH = 6


def current_request_id() -> str | None:
    """Return the correlation id of the active request, if any."""
    return _request_id.get()


def set_request_id(value: str) -> Token[str | None]:
    """Bind a correlation id to the current context."""
    return _request_id.set(value)


def reset_request_id(token: Token[str | None]) -> None:
    """Restore the previous correlation id."""
    _request_id.reset(token)


def redact(value: Any, *, depth: int = 0) -> Any:
    """Return a copy of a log value with sensitive keys masked."""
    if depth >= _MAX_REDACTION_DEPTH:
        return "[TRUNCATED]"
    if isinstance(value, dict):
        redacted: dict[str, Any] = {}
        for key, item in value.items():
            key_text = str(key)
            if any(part in key_text.lower() for part in _SENSITIVE_KEY_PARTS):
                redacted[key_text] = _REDACTED
            else:
                redacted[key_text] = redact(item, depth=depth + 1)
        return redacted
    if isinstance(value, (list, tuple, set)):
        return [redact(item, depth=depth + 1) for item in value]
    return value


class JsonFormatter(logging.Formatter):
    """Render log records as one JSON object per line."""

    def __init__(self, *, service: str, environment: str) -> None:
        super().__init__()
        self._service = service
        self._environment = environment

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": self._service,
            "environment": self._environment,
        }

        request_id = current_request_id()
        if request_id is not None:
            payload["request_id"] = request_id

        for key, value in record.__dict__.items():
            if key in _RESERVED_RECORD_KEYS or key.startswith("_"):
                continue
            if any(part in key.lower() for part in _SENSITIVE_KEY_PARTS):
                payload[key] = _REDACTED
            else:
                payload[key] = redact(value)

        if record.exc_info:
            payload["exception"] = redact(self.formatException(record.exc_info))

        return json.dumps(payload, ensure_ascii=False, default=str)


def build_handler(*, service: str, environment: str, level: int) -> logging.Handler:
    """Create the JSON stream handler used by the application."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    handler.setFormatter(JsonFormatter(service=service, environment=environment))
    return handler


def configure_logging(*, level: str, service: str, environment: str) -> None:
    """Configure application and Uvicorn loggers with a single JSON handler."""
    numeric_level = logging.getLevelNamesMapping().get(level.upper(), logging.INFO)
    handler = build_handler(service=service, environment=environment, level=numeric_level)

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(numeric_level)
    root.addHandler(handler)

    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uvicorn_logger = logging.getLogger(logger_name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True
        uvicorn_logger.setLevel(numeric_level)
