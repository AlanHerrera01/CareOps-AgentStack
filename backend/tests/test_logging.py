"""Structured logging and redaction tests."""

import json
import logging

from app.core.logging import (
    JsonFormatter,
    build_handler,
    configure_logging,
    current_request_id,
    reset_request_id,
    set_request_id,
)


def _record(message: str = "event") -> logging.LogRecord:
    return logging.LogRecord(
        name="careops.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg=message,
        args=(),
        exc_info=None,
    )


def test_formatter_emits_json_with_service_metadata() -> None:
    formatter = JsonFormatter(service="careops-api", environment="test")

    payload = json.loads(formatter.format(_record("service_started")))

    assert payload["level"] == "INFO"
    assert payload["logger"] == "careops.test"
    assert payload["message"] == "service_started"
    assert payload["service"] == "careops-api"
    assert payload["environment"] == "test"
    assert "timestamp" in payload


def test_formatter_includes_request_id() -> None:
    formatter = JsonFormatter(service="careops-api", environment="test")
    token = set_request_id("correlation-1")

    try:
        payload = json.loads(formatter.format(_record()))
    finally:
        reset_request_id(token)

    assert payload["request_id"] == "correlation-1"
    assert current_request_id() is None


def test_formatter_redacts_sensitive_extra_fields() -> None:
    formatter = JsonFormatter(service="careops-api", environment="test")
    record = _record()
    record.__dict__["api_key"] = "not-a-real-key"
    record.__dict__["context"] = {
        "authorization": "Bearer not-a-real-token",
        "safe": "value",
    }
    record.__dict__["nested"] = [{"password": "not-a-real-password"}]

    payload = json.loads(formatter.format(record))

    assert payload["api_key"] == "[REDACTED]"
    assert payload["context"]["authorization"] == "[REDACTED]"
    assert payload["context"]["safe"] == "value"
    assert payload["nested"][0]["password"] == "[REDACTED]"  # noqa: S105
    assert "not-a-real" not in json.dumps(payload)


def test_handler_uses_json_formatter() -> None:
    handler = build_handler(service="careops-api", environment="test", level=logging.DEBUG)

    assert isinstance(handler.formatter, JsonFormatter)


def test_configure_logging_is_idempotent() -> None:
    configure_logging(level="DEBUG", service="careops-api", environment="test")
    configure_logging(level="INFO", service="careops-api", environment="test")

    root = logging.getLogger()
    assert root.level == logging.INFO
    assert len(root.handlers) == 1
    assert isinstance(root.handlers[0].formatter, JsonFormatter)
    assert logging.getLogger("uvicorn.access").propagate is True
