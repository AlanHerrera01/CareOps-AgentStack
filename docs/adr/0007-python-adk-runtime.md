# ADR-0007: Python ADK as the agent runtime

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [External integrations](../architecture/external-integrations.md), [Agent architecture](../architecture/agent-architecture.md)

## Context

CareOps AI needs an agent runtime that supports multiple specialized agents,
sessions, tool invocation, Gemini models and MCP. The two official ADK options
are Python (`google-adk`) and TypeScript (`@google/adk`).

The TypeScript ADK 2.6.0 requires `@google/genai ^2.29.1`, while the current
JavaScript Gemini SDK is `3.9.0`. Adopting the TypeScript ADK would force a
downgrade or a second, conflicting Gemini SDK in the frontend workspace. The
backend already owns orchestration, persistence, policy and secrets, so a second
runtime service would add deployment and contract overhead.

## Decision

- Use Python ADK 2.16.1 as the only agent runtime.
- Host it inside the backend service; do not create a separate agent container
  in the first integration phase.
- Use the Python Gemini SDK (`google-genai` 3.9.0).
- Install ADK with the MCP extra (`google-adk[mcp]`) when the integration phase
  starts.
- Use ADK sessions (`InMemorySessionService` for tests, a persistent service for
  the demo) and keep session storage separate from domain tables until retention
  and migration rules exist.
- Construct `McpToolset` in Python code, never from untrusted agent
  configuration.
- Set the model explicitly for every agent; do not rely on ADK's default.

## Consequences

### Positive

- One language and one process for orchestration, policy and agent execution.
- No Gemini SDK conflict and no cross-language agent contract.
- ADK provides sessions, runners, tool integration and MCP support.
- ADK's SQLite session service matches the persistence direction of the project.

### Negative / trade-offs

- Python ADK's fast release cadence requires pinned versions and regression
  tests.
- ADK's default model (`gemini-2.5-flash`) is not the project choice and must be
  overridden everywhere.
- MCP SDK 2.x uses `httpx2`, which limits HTTPX-based OpenTelemetry tracing.
- ADK adds FastAPI and Starlette dependencies that must coexist with the
  existing pins.

### Follow-up

- Verify the full dependency set with a real install and test run.
- Add a fake-model adapter so agent tests do not need credentials.
- Decide the session persistence and retention policy before the first demo.
- Add MCP-level spans to compensate for the tracing gap.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| TypeScript ADK | Conflicts with the current `@google/genai` 3.x line |
| LangGraph or custom loop | More glue code for sessions, tools and MCP; less standardized |
| Separate agent microservice | Extra deployment, auth and contract surface for a demo |
| Direct Gemini SDK calls | No agent/session/tool abstractions; would be rebuilt poorly |

## References

- [External integrations](../architecture/external-integrations.md)
- [Agent architecture](../architecture/agent-architecture.md)
- [ADR-0008: Gemini model strategy](0008-gemini-model-strategy.md)
- [ADR-0009: MCP transport and trust](0009-mcp-transport-and-trust.md)
