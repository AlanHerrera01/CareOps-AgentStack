# ADR-0008: Gemini model allowlist and structured outputs

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [External integrations](../architecture/external-integrations.md), [Agent architecture](../architecture/agent-architecture.md)

## Context

Gemini models differ in latency, cost, context window and reasoning depth. The
model catalog changes quickly, preview models have stricter quotas, and relying
on an SDK default can silently select an unintended model. Agents also need
machine-readable output that the application can validate before using it.

## Decision

- Define an explicit model allowlist in configuration and validate it at startup.
- Route work by role:
  - `gemini-4-hydrogen` as the default for orchestration and diagnosis.
  - `gemini-4-neon` for impact assessment.
  - `gemini-4-carbon` for recovery planning and independent verification.
  - `gemini-3.5-flash-lite` for cheap classification and routine validation.
- Set the model explicitly on every ADK `Gemini` instance; never inherit the ADK
  default.
- Use structured outputs with Pydantic schemas for evidence, hypotheses, impact,
  plans, validation and verification.
- Keep Gemini server-side. The browser never receives the key or calls Gemini.
- Use the default `generate_content` path. Do not opt into stateful Interactions
  API unless a concrete need appears; ADK sessions are the source of
  conversational state.
- Apply per-run token and step budgets, bounded retries with jitter, and a
  circuit breaker for 429/5xx responses.
- Treat pricing and model availability as volatile; the allowlist and routing are
  configuration, not hard-coded domain logic.

## Consequences

### Positive

- Predictable cost and latency per agent role.
- Schema-validated outputs are safer to persist and execute.
- Model changes become a configuration review, not a code rewrite.
- Degradation is explicit when a model is unavailable.

### Negative / trade-offs

- More configuration and startup validation.
- Model names and prices may change during the hackathon.
- Structured outputs constrain narrative richness.
- Multiple models increase the test matrix.

### Follow-up

- Record token usage per agent and per investigation.
- Add a fake LLM adapter for deterministic tests.
- Re-verify model availability and pricing before the demo.
- Document the fallback model and the user-visible degradation message.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| One model for everything | Poor cost/latency fit across simple and complex tasks |
| Rely on ADK default | Unintended model and cost; stale default |
| Free-form JSON parsing | Brittle and unsafe for execution decisions |
| Stateful Interactions API | Duplicates ADK session state and adds a second state source |
| Multiple providers | Extra credentials and inconsistent behavior for the demo |

## References

- [External integrations](../architecture/external-integrations.md)
- [Agent architecture](../architecture/agent-architecture.md)
- [Threat model](../security/threat-model.md)
