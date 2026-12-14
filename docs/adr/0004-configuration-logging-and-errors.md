# ADR-0004: Typed configuration, JSON logging and safe errors

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Architecture overview](../architecture/overview.md), [Threat model](../security/threat-model.md)

## Context

The API needs predictable configuration across development, test and production,
structured logs that can be correlated, and error responses that do not leak
internals. Later phases add API keys and vendor endpoints, increasing the cost of
ad-hoc environment access and verbose error handling.

## Decision

### Configuration

- Use Pydantic Settings with the `CAREOPS_` prefix.
- Load the root `.env` file regardless of the working directory.
- Validate types and allowed values at startup.
- Keep public frontend configuration limited to `VITE_API_BASE_URL`.
- Resolve secrets through a dedicated port in later phases; application and
  domain code do not read environment variables directly.
- Missing credentials disable a capability explicitly; they never trigger an
  insecure fallback.

### Logging

- Emit structured JSON through the standard logging module.
- Include service, version, environment, level and correlation identifiers.
- Log lifecycle events and safe exception context.
- Do not log prompts, model responses, tool payloads, credentials or headers by
  default.

### Errors

- Return a stable envelope: `{ "error": { "code", "message" } }`.
- Use machine-readable codes and safe human messages.
- Never include stack traces, SQL, vendor responses or secrets.
- Keep unexpected exceptions at `500 internal_error` and audit the real cause
  server-side.

### CORS

- Allow only explicitly configured origins.
- Do not allow credentials.
- Add methods only when a real endpoint requires them.

## Consequences

### Positive

- Misconfiguration fails at startup rather than mid-demo.
- Logs are searchable and correlate API, agent and tool activity.
- Error responses are safe for browsers and demos.
- Secret handling has a clear architectural home.

### Negative / trade-offs

- Structured logs are less convenient to read raw.
- Strict validation requires updating settings and tests together.
- The safe envelope hides detail; debugging relies on server logs.

### Follow-up

- Add a request id middleware when the first mutating endpoint appears.
- Document each new setting in `.env.example` with a fictitious value.
- Add redaction tests for every new log site.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| `os.environ` access scattered in code | Untestable, unsafe and hard to validate |
| Plain-text logs | Hard to correlate and parse in CI |
| Detailed error messages with stack traces | Leaks internals and secrets |
| `allow_origins=["*"]` | Unacceptable even for a demo with credentials later |

## References

- [Threat model](../security/threat-model.md)
- [API contract](../api/api-contract.md)
- [External integrations](../architecture/external-integrations.md)
