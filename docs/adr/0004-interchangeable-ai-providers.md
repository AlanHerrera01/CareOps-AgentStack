# ADR 0004 — Interchangeable AI providers behind an application port

- Status: Accepted
- Date: 2026-12-13

## Context

The provider may change more than once: Gemini now, Bedrock when access is
granted, a deterministic fake in tests. If the orchestrator imports a vendor SDK
directly, each change touches business logic and tests.

## Decision

Declare a framework-free port, `LLMProvider`, in `app/application/ports/llm.py`:

- provider-neutral request, message, response and usage types;
- an async `generate(request)` method;
- a stable `name` property.

Infrastructure adapters implement the port:

| Adapter | Purpose | Phase 01 behavior |
| --- | --- | --- |
| `FakeLLMProvider` | deterministic tests and offline demos | returns scripted text |
| `GeminiLLMProvider` | temporary hosted provider | validates config, no network call |
| `BedrockLLMProvider` | target AWS provider | validates config, no network call |

`build_llm_provider(settings)` is the only place that maps configuration to a
concrete adapter. Business logic depends on the port, never on a vendor module.

Adding Bedrock later means implementing one adapter and one test suite, not
editing use cases.

## Consequences

### Positive

- Provider swaps are isolated and reviewable.
- Tests use the fake provider with no network access.
- The same orchestration can run on Gemini or Bedrock.

### Negative / accepted trade-offs

- The neutral model hides vendor-specific features until they are modeled.
- Structured output differs across providers and needs an adapter strategy.
- A fake provider can mask integration issues if it is used outside tests.

## Alternatives considered

- Import the Gemini SDK directly in use cases: rejected because it couples the
  core to a temporary vendor.
- Use a third-party framework abstraction: rejected for Phase 01 because it adds
  a dependency and a compatibility claim the project cannot yet verify.
