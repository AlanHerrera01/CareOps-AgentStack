"""Framework-free application errors with stable public codes."""

from typing import Any


class ApplicationError(Exception):
    """Base class for expected application failures."""

    code = "application_error"
    status_code = 400
    default_message = "The request could not be completed."

    def __init__(
        self,
        message: str | None = None,
        *,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.details = details
        super().__init__(self.message)


class ResourceNotFoundError(ApplicationError):
    """A requested read-model resource does not exist."""

    code = "not_found"
    status_code = 404
    default_message = "The requested resource was not found."

    def __init__(self, resource: str, identifier: str) -> None:
        super().__init__(f"{resource} '{identifier}' was not found.")


class LLMProviderConfigurationError(ApplicationError):
    """The selected AI provider is missing required configuration."""

    code = "llm_provider_configuration_error"
    status_code = 503
    default_message = "The selected AI provider is not configured."


class LLMProviderNotImplementedError(ApplicationError):
    """The selected provider adapter is not implemented yet."""

    code = "llm_provider_not_implemented"
    status_code = 503
    default_message = "The selected AI provider is not available in this phase."


class LLMRuntimeError(ApplicationError):
    """The provider failed while generating a response."""

    code = "llm_runtime_error"
    status_code = 502
    default_message = "The AI provider could not complete the request."
