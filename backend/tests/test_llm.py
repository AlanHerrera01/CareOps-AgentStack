"""Provider-independent LLM contract and adapter tests."""

import asyncio

import pytest
from pydantic import SecretStr

from app.application.errors import (
    LLMProviderConfigurationError,
    LLMProviderNotImplementedError,
)
from app.application.ports.llm import LLMMessage, LLMRequest
from app.core.config import Settings
from app.infrastructure.llm import (
    BedrockLLMProvider,
    FakeLLMProvider,
    GeminiLLMProvider,
    build_llm_provider,
)


def _request(model: str = "test-model") -> LLMRequest:
    message = LLMMessage(role="user", content="Analyze synthetic incident.")
    return LLMRequest(messages=(message,), model=model)


def test_fake_provider_returns_scripted_responses() -> None:
    provider = FakeLLMProvider(["first", "second"])

    first = asyncio.run(provider.generate(_request()))
    second = asyncio.run(provider.generate(_request()))
    third = asyncio.run(provider.generate(_request()))

    assert [first.text, second.text, third.text] == ["first", "second", "second"]
    assert first.provider == "fake"
    assert first.model == "test-model"
    assert len(provider.requests) == 3


def test_fake_provider_requires_a_response() -> None:
    with pytest.raises(ValueError):
        FakeLLMProvider([])


def test_llm_request_rejects_invalid_values() -> None:
    message = LLMMessage(role="user", content="hello")

    with pytest.raises(ValueError):
        LLMMessage(role="user", content="  ")
    with pytest.raises(ValueError):
        LLMRequest(messages=(), model="test-model")
    with pytest.raises(ValueError):
        LLMRequest(messages=(message,), model=" ")
    with pytest.raises(ValueError):
        LLMRequest(messages=(message,), model="test-model", temperature=3.0)
    with pytest.raises(ValueError):
        LLMRequest(messages=(message,), model="test-model", max_output_tokens=0)


def test_gemini_requires_configuration() -> None:
    with pytest.raises(LLMProviderConfigurationError):
        GeminiLLMProvider(api_key=None, model="gemini-test")
    with pytest.raises(LLMProviderConfigurationError):
        GeminiLLMProvider(api_key=SecretStr("  "), model="gemini-test")
    with pytest.raises(LLMProviderConfigurationError):
        GeminiLLMProvider(api_key=SecretStr("not-a-real-key"), model=" ")


def test_gemini_fails_explicitly_without_calling_the_network() -> None:
    provider = GeminiLLMProvider(api_key=SecretStr("not-a-real-key"), model="gemini-test")

    assert provider.name == "gemini"
    assert provider.model == "gemini-test"
    with pytest.raises(LLMProviderNotImplementedError):
        asyncio.run(provider.generate(_request()))


def test_bedrock_requires_configuration() -> None:
    with pytest.raises(LLMProviderConfigurationError):
        BedrockLLMProvider(region=" ", model_id="model")
    with pytest.raises(LLMProviderConfigurationError):
        BedrockLLMProvider(region="us-east-1", model_id=" ")


def test_bedrock_fails_explicitly_without_calling_the_network() -> None:
    provider = BedrockLLMProvider(
        region="us-east-1",
        model_id="us.amazon.nova-2-lite-v1:0",
    )

    assert provider.name == "bedrock"
    assert provider.region == "us-east-1"
    assert provider.model_id == "us.amazon.nova-2-lite-v1:0"
    with pytest.raises(LLMProviderNotImplementedError):
        asyncio.run(provider.generate(_request()))


def test_factory_builds_the_configured_provider() -> None:
    fake = build_llm_provider(Settings(_env_file=None, llm_provider="fake"))
    gemini = build_llm_provider(
        Settings(
            _env_file=None,
            llm_provider="gemini",
            gemini_api_key=SecretStr("not-a-real-key"),
            gemini_model="gemini-test",
        )
    )
    bedrock = build_llm_provider(
        Settings(
            _env_file=None,
            llm_provider="bedrock",
            aws_region="us-east-1",
            bedrock_model_id="us.amazon.nova-2-lite-v1:0",
        )
    )

    assert isinstance(fake, FakeLLMProvider)
    assert isinstance(gemini, GeminiLLMProvider)
    assert isinstance(bedrock, BedrockLLMProvider)
