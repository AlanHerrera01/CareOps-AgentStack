"""Google Gemini adapter placeholder.

Phase 01 deliberately does not call the Gemini API. The adapter validates the
provider configuration and fails fast if generation is attempted, so the system
never pretends an integration is active.
"""

from pydantic import SecretStr

from app.application.errors import (
    LLMProviderConfigurationError,
    LLMProviderNotImplementedError,
)
from app.application.ports.llm import LLMRequest, LLMResponse


class GeminiLLMProvider:
    """Provider placeholder for the temporary Gemini integration."""

    def __init__(self, *, api_key: SecretStr | None, model: str) -> None:
        if api_key is None or not api_key.get_secret_value().strip():
            raise LLMProviderConfigurationError("GEMINI_API_KEY is required for Gemini.")
        if not model.strip():
            raise LLMProviderConfigurationError("GEMINI_MODEL is required for Gemini.")
        self._api_key = api_key
        self._model = model.strip()

    @property
    def name(self) -> str:
        """Stable provider identifier."""
        return "gemini"

    @property
    def model(self) -> str:
        """Configured Gemini model identifier."""
        return self._model

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Refuse until the Gemini adapter is implemented."""
        raise LLMProviderNotImplementedError(
            "Gemini generation is not implemented in Phase 01. No network call was made."
        )
