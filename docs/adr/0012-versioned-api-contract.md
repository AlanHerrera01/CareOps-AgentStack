# ADR-0012: Versioned API with explicit contracts

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [API contract](../api/api-contract.md), [Architecture overview](../architecture/overview.md)

## Context

The frontend, tests and future integrations depend on stable HTTP contracts. The
project will add mutating endpoints, streaming events, approvals and sandbox
execution. Ad-hoc endpoints and inconsistent error handling would make the demo
brittle and the frontend hard to type.

## Decision

- Version the API under `/api/v1`.
- Use JSON, `snake_case`, UUIDs and RFC 3339 UTC timestamps.
- Keep the safe error envelope with stable machine-readable codes.
- Return `202 Accepted` for asynchronous investigations and executions.
- Use `Idempotency-Key` for execution and `If-Match` for optimistic concurrency.
- Use cursor pagination with opaque cursors.
- Stream investigation progress with Server-Sent Events.
- Publish OpenAPI at `/openapi.json` and `/docs`.
- Allow additive fields within `v1`; breaking changes require `v2`.
- Keep the frontend contract tests aligned with the API.
- Do not implement endpoints before their use case and threat-model review.

## Consequences

### Positive

- Typed frontend clients and predictable tests.
- Safe retries for execution and creation.
- Streaming progress without polling every resource.
- Clear deprecation path.

### Negative / trade-offs

- More upfront design than ad-hoc endpoints.
- SSE adds connection management and reconnect handling.
- Idempotency and version checks add storage and tests.
- The contract document must be maintained with the OpenAPI schema.

### Follow-up

- Add request id and correlation id to the error envelope.
- Add contract tests that compare frontend types with the OpenAPI schema.
- Add rate-limit headers when middleware exists.
- Document authentication and role requirements before mutating endpoints ship.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| GraphQL | More flexibility than needed; harder authorization and caching for the demo |
| RPC-style endpoints | Less natural for resource-oriented incidents and actions |
| Unversioned API | No safe evolution path |
| Polling only | Higher latency and load for agent progress |
| Detailed vendor errors | Leaks internals and ties clients to providers |

## References

- [API contract](../api/api-contract.md)
- [Threat model](../security/threat-model.md)
- [Requirements](../requirements/requirements.md)
