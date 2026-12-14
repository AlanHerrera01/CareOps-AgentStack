"""Provider factory selected by configuration."""

from app.application.ports.llm import LLMProvider
from app.core.config import Settings
from app.infrastructure.llm.bedrock import BedrockLLMProvider
from app.infrastructure.llm.fake import FakeLLMProvider
from app.infrastructure.llm.gemini import GeminiLLMProvider


def build_llm_provider(settings: Settings) -> LLMProvider:
    """Build the configured provider without performing a model call."""
    if settings.llm_provider == "fake":
        return FakeLLMProvider()
    if settings.llm_provider == "gemini":
        return GeminiLLMProvider(
            api_key=settings.gemini_api_key,
            model=settings.gemini_model,
        )
    return BedrockLLMProvider(
        region=settings.aws_region,
        model_id=settings.bedrock_model_id,
    )
