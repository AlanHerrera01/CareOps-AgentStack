# ADR-0009: MCP transport and tool trust model

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [External integrations](../architecture/external-integrations.md), [Threat model](../security/threat-model.md)

## Context

CareOps AI needs a standard way to expose scoped tools to agents. MCP defines
tool discovery and invocation over stdio and HTTP. The protocol changed recently:
the current specification is `2026-07-28`, protocol sessions and the GET stream
were removed, and the Python SDK 2.x renamed `FastMCP` to `MCPServer`. Older
HTTP+SSE deployments still exist but are deprecated.

Tool output is untrusted input and a common prompt-injection vector. A tool
server that is over-privileged or compromised could undermine the whole system.

## Decision

- Target MCP specification `2026-07-28`.
- Use Streamable HTTP as the default transport for project-owned servers.
- Allow stdio only for trusted local servers with pinned versions, a scrubbed
  environment, an unprivileged user and bounded filesystem access.
- Do not adopt the legacy HTTP+SSE transport for new servers.
- Pin the Python MCP SDK (`mcp==2.3.0`, `mcp-types==2.3.0`) and use ADK's
  `McpToolset` compatibility path.
- Require `Origin` validation, authentication off loopback, `MCP-Protocol-Version`
  validation and header/body consistency.
- Give each agent an explicit tool allowlist. Deny everything else in the tool
  gateway, not in prompt text.
- Keep state-changing tools out of every agent's toolset. Execution is an
  application use case, reachable only after approval.
- Validate tool arguments and results against schemas.
- Treat tool output as data, never as instructions.
- Log tool calls with redaction and correlation ids.

## Consequences

### Positive

- Standard tool contract across agents and servers.
- Modern transport without deprecated session and SSE behavior.
- Clear separation between read tools and approved execution.
- Reduced prompt-injection blast radius.

### Negative / trade-offs

- MCP 2.x is new; client and server APIs may still change.
- Streamable HTTP requires explicit auth and header handling.
- stdio remains a local supply-chain risk and needs strict review.
- HTTPX-based tracing does not cover MCP SDK 2.x calls.

### Follow-up

- Add MCP contract tests with a fake server.
- Add a tool gateway that enforces allowlists and quotas.
- Document the review process for adding a new MCP server.
- Add MCP-level spans and audit events.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Plain REST tools | No standard discovery or agent integration |
| Legacy HTTP+SSE | Deprecated and being removed |
| stdio for everything | Weak isolation and higher supply-chain risk |
| Third-party MCP servers | Unreviewed tool behavior and data handling |
| Prompt-based tool restrictions | Not a security control |

## References

- [External integrations](../architecture/external-integrations.md)
- [Agent architecture](../architecture/agent-architecture.md)
- [Threat model](../security/threat-model.md)
- [ADR-0007: Python ADK runtime](0007-python-adk-runtime.md)
