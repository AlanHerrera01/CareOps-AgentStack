# ADR-0010: Sandbox strategy with Sandcovery and Docker fallback

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [External integrations](../architecture/external-integrations.md), [Threat model](../security/threat-model.md)

## Context

CareOps AI must execute approved recovery actions without touching real
infrastructure. The demo needs strong isolation, short-lived environments and a
path that works offline when the network or credentials are unavailable.

Sandcovery is a hosted sandbox router that uses the user's provider credentials
and enforces TTL-based teardown. Local Docker is available on the developer
machine but the backend container intentionally does not mount the Docker socket.

## Decision

- Use Sandcovery as the primary sandbox provider for the hosted demo.
- Require a server-side `SANDCOVERY_API_KEY` plus provider credentials; never
  expose either to the browser or a sandbox.
- Scope keys with spend, provider, concurrency and TTL limits.
- Use a TTL for every sandbox, default egress to `deny_all`, and pass no project
  secrets in `env`.
- Use idempotency keys for creation and execution.
- Treat snapshots as untrusted artifacts with a short retention.
- Provide a local Docker fallback for offline and no-credential operation.
- Run the Docker fallback as a **separate worker**, either a dedicated Compose
  service/profile or a developer-only host script. The API reaches it through a
  narrow port; the API container never mounts the Docker socket.
- Keep a provider-neutral `SandboxPort`; vendor types stay in Infrastructure.
- Fail explicitly when neither provider is available. Do not silently execute
  outside a sandbox.

## Consequences

### Positive

- Hosted execution without building a sandbox platform.
- The demo can run offline with the Docker fallback.
- Strong teardown and cost controls are possible through key scopes.
- The API remains isolated from Docker control.

### Negative / trade-offs

- Sandcovery adds a third-party dependency, credentials and cost.
- The Docker fallback needs a separate process and its own hardening.
- Provider behavior and errors vary; the adapter must normalize them.
- Snapshots require a trust and scanning policy.

### Follow-up

- Select the Sandcovery plan before the demo.
- Implement the fallback worker with the same port contract.
- Add TTL and teardown tests that verify cleanup on failure.
- Decide whether snapshots are needed at all; default to no snapshots.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Only Sandcovery | No offline path and a hosted dependency |
| Only local Docker | Weak isolation and host-specific setup |
| Mount the Docker socket in the API | Unacceptable host-compromise risk |
| Run actions on the host | Violates the core safety objective |
| No sandbox, simulation only | Less credible execution and validation evidence |

## References

- [External integrations](../architecture/external-integrations.md)
- [Threat model](../security/threat-model.md)
- [ADR-0005: Hardened containers](0005-hardened-containers.md)
- [Agent architecture](../architecture/agent-architecture.md)
