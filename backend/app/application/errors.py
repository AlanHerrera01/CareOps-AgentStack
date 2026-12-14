"""Application-level errors that presentation can translate to safe responses."""

from typing import ClassVar


class ApplicationError(Exception):
    """Base class for recoverable application failures."""

    code: ClassVar[str] = "application_error"
    status_code: ClassVar[int] = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidRequest(ApplicationError):
    """Raised when a request value is syntactically or semantically invalid."""

    code: ClassVar[str] = "invalid_request"


class InvalidCursor(InvalidRequest):
    """Raised when a pagination cursor cannot be decoded or verified."""


class ResourceNotFound(ApplicationError):
    """Raised when a requested domain record does not exist."""

    code: ClassVar[str] = "not_found"
    status_code: ClassVar[int] = 404


class StorageUnavailable(ApplicationError):
    """Raised when the persistence layer cannot serve the request."""

    code: ClassVar[str] = "unavailable"
    status_code: ClassVar[int] = 503
