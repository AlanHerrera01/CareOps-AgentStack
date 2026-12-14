"""Tests for JSON logging configuration."""

import json
import logging
import sys

from app.core.logging import JsonFormatter, configure_logging


def test_json_formatter_serializes_extra_fields_and_exceptions() -> None:
    formatter = JsonFormatter()

    try:
        raise ValueError("boom")
    except ValueError:
        record = logging.LogRecord(
            name="test.logger",
            level=logging.ERROR,
            pathname=__file__,
            lineno=10,
            msg="failed %s",
            args=("operation",),
            exc_info=sys.exc_info(),
        )

    record.__dict__["request_id"] = "req-1"

    payload = json.loads(formatter.format(record))

    assert payload["level"] == "ERROR"
    assert payload["logger"] == "test.logger"
    assert payload["message"] == "failed operation"
    assert payload["request_id"] == "req-1"
    assert "ValueError: boom" in payload["exception"]


def test_configure_logging_installs_json_handler_and_propagation() -> None:
    try:
        configure_logging("WARNING")

        root_logger = logging.getLogger()
        uvicorn_logger = logging.getLogger("uvicorn.access")

        assert root_logger.level == logging.WARNING
        assert any(isinstance(handler.formatter, JsonFormatter) for handler in root_logger.handlers)
        assert uvicorn_logger.propagate is True
        assert uvicorn_logger.handlers == []
    finally:
        configure_logging("INFO")
