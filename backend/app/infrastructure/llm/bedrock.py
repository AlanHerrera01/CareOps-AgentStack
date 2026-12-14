"""Amazon Bedrock adapter placeholder.

The account currently cannot access Amazon Bedrock (access error 002). The
adapter exists to keep the provider boundary stable; it performs no network call
and must not be reported as a working integration until it is implemented and
verified against the service.
"""

from app.application.errors import (
    LLMProviderConfigurationError,
    LLMProviderNotImplementedError,
)
from app.application.ports.llm import LLMRequest, LLMResponse


class BedrockLLMProvider:
    """Provider placeholder for a future Amazon Bedrock integration."""

    def __init__(self, *, region: str, model_id: str) -> None:
        if not region.strip():
            raise LLMProviderConfigurationError("AWS_REGION is required for Amazon Bedrock.")
        if not model_id.strip():
            raise LLMProviderConfigurationError("BEDROCK_MODEL_ID is required for Amazon Bedrock.")
        self._region = region.strip()
        self._model_id = model_id.strip()

    @property
    def name(self) -> str:
        """Stable provider identifier."""
        return "bedrock"

    @property
    def region(self) -> str:
        """Configured AWS region."""
        return self._region

    @property
    def model_id(self) -> str:
        """Configured Bedrock model identifier."""
        return self._model_id

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Refuse until the Bedrock adapter is implemented and verified."""
        raise LLMProviderNotImplementedError(
            "Amazon Bedrock generation is not implemented in Phase 01. No network call was made."
        )
