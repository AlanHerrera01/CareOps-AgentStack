"""Provider-independent language model contract.

The contract lives in the application layer. Adapters in
`app.infrastructure.llm` translate vendor SDKs into these plain types, so Gemini
can be replaced by Amazon Bedrock without changing use cases or the domain.
"""

from dataclasses import dataclass, field
from typing import Literal, Protocol, runtime_checkable

MessageRole = Literal["system", "user", "assistant"]


@dataclass(frozen=True, slots=True)
class LLMMessage:
    """One message in a provider-neutral conversation."""

    role: MessageRole
    content: str

    def __post_init__(self) -> None:
        if not self.content.strip():
            raise ValueError("LLMMessage content must not be empty.")


@dataclass(frozen=True, slots=True)
class LLMRequest:
    """A provider-neutral generation request."""

    messages: tuple[LLMMessage, ...]
    model: str
    temperature: float = 0.0
    max_output_tokens: int = 1024
    response_schema: dict[str, object] | None = None

    def __post_init__(self) -> None:
        if not self.messages:
            raise ValueError("LLMRequest must contain at least one message.")
        if not self.model.strip():
            raise ValueError("LLMRequest model must not be empty.")
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("LLMRequest temperature must be between 0.0 and 2.0.")
        if self.max_output_tokens < 1:
            raise ValueError("LLMRequest max_output_tokens must be positive.")


@dataclass(frozen=True, slots=True)
class LLMUsage:
    """Token usage reported by a provider, when available."""

    input_tokens: int = 0
    output_tokens: int = 0


@dataclass(frozen=True, slots=True)
class LLMResponse:
    """A provider-neutral generation result."""

    text: str
    model: str
    provider: str
    usage: LLMUsage = field(default_factory=LLMUsage)


@runtime_checkable
class LLMProvider(Protocol):
    """Port implemented by Gemini, Bedrock and fake adapters."""

    @property
    def name(self) -> str:
        """Stable provider identifier."""
        ...

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate one response for the given request."""
        ...
