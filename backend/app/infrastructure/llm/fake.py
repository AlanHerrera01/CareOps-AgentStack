"""Deterministic in-memory provider for tests and offline demos."""

from collections.abc import Sequence

from app.application.ports.llm import LLMRequest, LLMResponse, LLMUsage


class FakeLLMProvider:
    """Return scripted text without network access.

    The final response is repeated if more calls are made than responses were
    supplied. Every request is recorded so policy and prompt tests can inspect it.
    """

    def __init__(self, responses: Sequence[str] | None = None) -> None:
        self._responses = tuple(responses) if responses is not None else ("Synthetic response.",)
        if not self._responses:
            raise ValueError("FakeLLMProvider requires at least one response.")
        self._calls = 0
        self.requests: list[LLMRequest] = []

    @property
    def name(self) -> str:
        """Stable provider identifier."""
        return "fake"

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Return the next scripted response."""
        self.requests.append(request)
        response_text = self._responses[min(self._calls, len(self._responses) - 1)]
        self._calls += 1
        return LLMResponse(
            text=response_text,
            model=request.model,
            provider=self.name,
            usage=LLMUsage(input_tokens=0, output_tokens=0),
        )
