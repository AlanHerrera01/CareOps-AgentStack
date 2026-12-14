# CareOps AI · Integraciones para la Hackathon AWS desde Cero 2026

[Documentación](../README.md) · [Diseño AWS y evidencias](aws.md) · [Decisiones técnicas](../adr/README.md)

La integración visible en el pitch conecta el navegador con FastAPI en Docker. El [cliente del catálogo](../../frontend/public/conexion.js) registra la ruta, el código HTTP y la duración de las solicitudes. Para reproducirlo basta con ejecutar Compose.

En la propuesta para AWS, EC2 alojaría los contenedores. DynamoDB conservaría el estado y S3 guardaría evidencias. CloudWatch reuniría registros y métricas. IAM delimitaría los permisos y Bedrock sería el proveedor previsto para los modelos.

## Investigación previa sobre proveedores y herramientas

El anexo de la fase 01.7 compara Gemini, ADK, MCP y Sandcovery. Las versiones y los enlaces corresponden a la investigación original del 12 de diciembre de 2026. Estas herramientas no intervienen en el caso de citas del video.

## 1. Purpose and constraints

The research answers four questions:

1. Which client libraries are compatible with the project runtime (Python 3.12,
   Node.js 24) and with each other?
2. Where does each integration belong in the Clean Architecture boundaries?
3. Which security controls and trust boundaries are mandatory before any code is
   written?
4. Which integration can be exercised offline or without credentials?

Hard constraints inherited from earlier phases:

- Synthetic data only. No real clinical, patient or institutional data.
- Secrets live only in local, untracked environment files. `.env.example` stays
  fictitious. Nothing sensitive reaches the browser or the Vite build.
- Least privilege for containers, agents, tools and sandboxes.
- The backend container does not mount the Docker socket and does not run
  privileged.
- Configuration is validated at startup; security controls are never disabled to
  work around an error.
- A phase only introduces what its own scope requires. Research artifacts are
  documentation, not partial implementations.

## 2. Version compatibility matrix

### 2.1 Python backend

| Package | Version | Requires Python | Key transitive constraints | Verdict |
| --- | --- | --- | --- | --- |
| `google-genai` | `3.9.0` | `>=3.11` | `pydantic>=2.12.5,<3`, `httpx>=0.28.1,<1` | Compatible |
| `google-adk` | `2.16.1` | `>=3.11` | `google-genai>=2.34,<4`, `fastapi>=0.133,<1`, `starlette>=1.3.1,<2`, `pydantic>=2.12,<3` | Compatible |
| `mcp` | `2.3.0` | `>=3.10` | pairs with `mcp-types==2.3.0` | Compatible (see 2.3) |
| `sandcovery` | `0.44.0` | `>=3.11.4` | hosted sandbox API client | Compatible |

`pip install --dry-run` resolved all four packages together with the existing
backend dependency set. No installation was performed in Phase 01.7.

Two ADK details matter for the dependency lock:

- MCP support is an **optional extra**: `google-adk[mcp]` pulls `mcp>=1.24,<3`.
  Installing bare `google-adk` does not guarantee the MCP client stack.
- `google-adk` 2.16.1 already contains an `IS_MCP_SDK_V2` compatibility switch
  and uses `httpx2` when MCP SDK 2.x is present. This is why `mcp==2.3.0` is a
  supported combination rather than an accidental one.

> **Tracing caveat.** Under MCP SDK 2.x, ADK cannot apply the OpenTelemetry HTTPX
> instrumentor to MCP HTTP calls because the SDK uses `httpx2`. MCP spans must be
> produced by the MCP layer itself or accepted as a gap. This is a telemetry
> limitation, not a functional blocker.

### 2.2 Node.js frontend

| Package | Version | Requires Node | Status |
| --- | --- | --- | --- |
| `@modelcontextprotocol/sdk` | `1.32.2` | `>=18` | Compatible |
| `@google/genai` | `3.9.0` | `>=22` | Compatible with Node 24 |
| `@google/adk` | `2.6.0` | current LTS | **Not adopted** |

`@google/adk@2.6.0` declares `@google/genai ^2.29.1`, which conflicts with the
current `@google/genai@3.9.0`. The TypeScript ADK is therefore not selected.
Python ADK is the single agent runtime for this project. The frontend keeps its
current role: it calls the CareOps API and never calls Gemini, MCP or Sandcovery
directly.

### 2.3 Protocol and API versions

| Component | Version | Notes |
| --- | --- | --- |
| MCP specification | `2026-07-28` | Current. Removed protocol sessions and the GET stream; Streamable HTTP is the remote transport. |
| MCP Python SDK | `2.3.0` | v2 API. `FastMCP` is now `MCPServer`; wire types moved to `mcp-types`; first-class `Client`. |
| MCP TypeScript SDK | `1.32.2` | Used only if a future tool needs a Node-based MCP server. |
| Gemini API | Interactions API + `generate_content` | Both documented; ADK defaults to `generate_content`. |
| Sandcovery API | `v1` | Hosted router at `https://www.sandcovery.com/api/v1`. |

## 3. Google Gemini

### 3.1 Authentication

- API keys are sent in the `x-goog-api-key` header (the SDKs do it
  automatically) or as a query parameter. Headers are mandatory for CareOps.
- A key is associated with a Google Cloud project; billing and quota are
  attributed to that project.
- Standard keys and authorization keys exist. CareOps uses a standard key stored
  server-side only, behind a secret provider or local untracked environment file.
- ADK and `google-genai` read `GOOGLE_API_KEY` (or `GEMINI_API_KEY`) from the
  environment. The CareOps settings object must expose the value through the
  `CAREOPS_` namespace and pass it explicitly to the client; the process
  environment is not the source of truth.
- No key is ever exposed through `VITE_*` variables, logs, error envelopes or the
  browser.

### 3.2 Candidate models

Pricing is USD per one million input/output tokens, verified 2026-12-12. Values
are recorded for planning only and may change.

| Model | Profile | Input | Output | Intended CareOps use |
| --- | --- | --- | --- | --- |
| `gemini-4-carbon` | Deliberate reasoning, 1M context, thinking low/medium/high | $4.00 | $20.00 | Complex root-cause analysis and recovery planning |
| `gemini-4-neon` | Balanced, extended thinking | $3.00 | $15.00 | Impact assessment and cross-signal correlation |
| `gemini-4-hydrogen` | Fast general-purpose default | $1.50 | $7.50 | Default agent model for routine triage |
| `gemini-3.5-flash-lite` | Fastest, high volume | $0.30 | $2.50 | Classification, extraction and cheap pre-filtering |

> **ADK default is stale for this project.** `google.adk.models.Gemini` defaults
> to `gemini-2.5-flash`. CareOps must set the model explicitly in every agent
> configuration and validate it at startup. Relying on the ADK default would
> silently select an unintended model.

Proposed routing for later phases: `gemini-4-hydrogen` as the default,
`gemini-4-carbon` only for escalated incidents, and `gemini-3.5-flash-lite` for
bounded classification tasks. Model selection is configuration, not domain
logic.

### 3.3 API surface

- The Gemini quickstart uses `client.interactions.create(...)`, which maps to
  `POST https://generativelanguage.googleapis.com/v1beta/interactions`.
- ADK 2.16.1 defaults to the traditional `generate_content` path. The
  Interactions API is opt-in through `Gemini(use_interactions_api=True)`.
- CareOps does not need stateful Gemini interactions: agent state belongs to ADK
  sessions, and the backend remains the system of record. Keeping the default
  `generate_content` path avoids a second source of conversational state.
- Structured outputs accept JSON Schema over REST and Pydantic models in Python.
  This is the preferred way to obtain machine-readable agent results (triage
  classification, extracted incident facts, validated tool inputs).

### 3.4 Rate limits and errors

- Limits are expressed per project as requests per minute (RPM), input tokens per
  minute (TPM) and requests per day (RPD).
- RPD resets at midnight Pacific time.
- Spend-based limits apply per tier (for example, $10 per 10 minutes at Tier 1).
- Exceeding a limit returns HTTP 429 `RESOURCE_EXHAUSTED`.
- Preview models have tighter limits than generally available models.
- Usage tiers are Free and Tier 1–3; production keys must be provisioned on the
  tier that matches expected demo and evaluation load.

Handling rules for later phases: bounded retries with jitter for 429 and 5xx,
a circuit breaker per model, per-request token budgets, and a safe error envelope
that never includes prompts, responses or key material. Agent runs must be
idempotent from the caller's perspective so a retry cannot duplicate a recovery
action.

## 4. Google Agent Development Kit

### 4.1 Why Python ADK

- Python ADK accepts the current `google-genai` 3.x line; the TypeScript ADK
  pins `@google/genai` 2.x.
- The backend is already Python and owns orchestration, persistence and
  authorization. Running the runtime in the backend avoids a second service and a
  cross-language contract in the hackathon timeframe.
- ADK ships session services, including an SQLite-backed implementation that
  matches the project's existing SQLite choice.

### 4.2 Runtime shape observed in 2.16.1

| Concern | API |
| --- | --- |
| Application container | `google.adk.apps.App(name=..., root_agent=..., plugins=[...])` |
| Execution | `Runner(app=..., session_service=..., artifact_service=..., memory_service=...)` |
| Sessions | `InMemorySessionService`, `SqliteSessionService`, `DatabaseSessionService`, `VertexAiSessionService` |
| Model | `google.adk.models.Gemini(model=..., client_kwargs={...})` |
| MCP tools | `google.adk.tools.mcp_tool.McpToolset` |
| MCP transports | `StdioConnectionParams`, `StreamableHTTPConnectionParams`, `SseConnectionParams` |

`Runner` requires a session service. `auto_create_session` defaults to `False`,
so a missing session raises unless the application creates sessions explicitly.
CareOps will create sessions deliberately: one session per investigation, keyed
by the synthetic incident identifier, never by patient data.

`McpToolset` exposes the controls CareOps needs:

- `tool_filter` to expose only the tools an agent is allowed to call.
- `tool_name_prefix` to keep tool names from different servers unambiguous.
- `require_confirmation` for actions that need human approval.
- `header_provider` to inject per-request identity or authorization headers.
- `tool_list_cache_ttl_seconds` to bound `tools/list` traffic.
- `use_mcp_resources`, `sampling_callback`, `elicitation_callback` and
  `message_handler` for advanced flows that CareOps does not plan to enable
  initially.

ADK also blocks stdio MCP servers supplied through an agent configuration file
unless `ALLOW_CONFIG_STDIO_SERVERS` is explicitly enabled, because a configured
`command` is launched as a local process. CareOps constructs toolsets in Python
code and never loads untrusted agent configuration.

### 4.3 Packaging and deployment notes

- Install `google-adk[mcp]` (plus `google-genai`, `mcp`, `sandcovery`) only in the
  phase that implements the integration.
- ADK brings FastAPI and Starlette. The existing backend pins must be checked for
  compatible ranges before the lockfile is updated; the dry-run resolved, but a
  real install and full test run are required.
- The agent runtime stays inside the backend service. It does not get its own
  public port or container in the first integration phase.
- Session storage uses the same SQLite database only if the transaction and
  migration story is clear. Until then, ADK sessions stay separate from domain
  tables and are treated as ephemeral runtime state.

## 5. Model Context Protocol

### 5.1 Transports

| Transport | Use | CareOps position |
| --- | --- | --- |
| stdio | Client launches a subprocess and speaks newline-delimited JSON-RPC | Local development and trusted, version-pinned servers only |
| Streamable HTTP | Single endpoint, POST with JSON or request-scoped SSE | Default for project-owned MCP servers |
| HTTP+SSE (`2024-11-05`) | Legacy two-endpoint transport | Not adopted |

The current specification (`2026-07-28`) removed protocol-level sessions and the
GET stream. Modern servers are detected and distinguished from initialize-era
servers for backward compatibility. New CareOps servers target the modern
behavior only.

### 5.2 Streamable HTTP security requirements

- Validate the `Origin` header and return `403` for unexpected origins.
- Bind to loopback when the server is local; never expose a local server on all
  interfaces.
- Require authentication for any non-loopback deployment.
- Send and validate `MCP-Protocol-Version`.
- Mirror routing information in headers (`Mcp-Method`, `Mcp-Name`, optional
  `Mcp-Param-*`). Mismatch between headers and body is a `HeaderMismatch` error
  (`-32020`).
- Use OAuth 2.1 for delegated authorization. The backend is the only MCP client;
  the browser never speaks MCP.

### 5.3 Python SDK 2.x

- `FastMCP` was renamed to `MCPServer`; the low-level `Server` was rebuilt.
- A first-class `Client` replaces the older client helpers.
- Wire types moved to the separate `mcp-types` package.
- ADK 2.16.1 detects SDK v2 and adapts its session manager, including the
  `httpx2` client factory.

### 5.4 Local server hardening

A stdio server is code downloaded from the internet and executed as the user.
Mandatory defaults for CareOps:

- Pin exact server versions; never run `npx -y <package>` or `uvx` against a
  floating latest tag in a demo or CI.
- Run the server as an unprivileged user with a read-only view of only the
  directories it needs.
- Scrub the environment; pass only the variables the server requires.
- Apply startup, call and idle timeouts.
- Expose a bounded tool list with `tool_filter`; do not let an agent discover
  destructive tools it has no business calling.
- Log tool calls with redaction. Never log credentials or full request bodies
  that may contain synthetic sensitive fields.

### 5.5 Tool trust model

Tool results are untrusted input. A compromised or buggy MCP server can return
text that attempts prompt injection, describes fake approvals or asks the agent to
call another tool. Mitigations:

- Treat tool output as data, never as instructions.
- Keep authorization decisions in the application layer, outside the model.
- Require explicit human confirmation for state-changing actions.
- Constrain each agent to a named toolset and deny everything else.
- Validate tool arguments and results against Pydantic schemas before use.

## 6. Sandcovery

### 6.1 What it is

Sandcovery is a hosted sandbox router, not a local Docker wrapper. A single API
routes Ephemeral Boxes across many upstream providers using the user's own
provider credentials, with no markup on those credentials.

| Item | Detail |
| --- | --- |
| API base | `https://www.sandcovery.com/api/v1` |
| MCP endpoint | `https://www.sandcovery.com/api/mcp` |
| Auth | Bearer API key with prefix `ak_` |
| Python SDK | `sandcovery==0.44.0`, Python `>=3.11.4` |
| Node SDK | `@sandcovery/sdk`, Node `>=24.14` |
| Coverage | 109 routed providers, 616 on board at research time |

### 6.2 Sandbox specification

- `ttl_seconds`: 60–86400, default 3600.
- `idle_timeout_seconds`: at least 60.
- `egress`: `allow_all`, `deny_all` or `allowlist`.
- `env`: accepted on create, never returned.
- `ports`, `os`, `arch`, `region`.
- `slug` or `slugs` (1–8) to select providers, with fallback when creation fails.
- Docker-in-sandbox and snapshots are available.

Lifecycle guarantees:

- Teardown is enforced at TTL even if the client crashes or loses connectivity.
- Creates are idempotent with `Idempotency-Key`.
- Snapshots are retained for 7 days; a snapshot file copy is capped at 1 GiB.

### 6.3 Keys, limits and billing

- An API key can restrict `spend_limit`, `allowed_providers`,
  `max_concurrent_sandboxes`, maximum TTL and expiry.
- Errors include `spend_limit_reached`, `concurrency_limit_reached`,
  `rate_limited`, `unsupported` and `provider_error`.
- Free plan: 500 vCPU-hours per month plus 250 per credential.
- Pro: $49/month, includes two Long-living Boxes.
- Enterprise: $199/month.
- Sandcovery CI requires Pro or Enterprise.

### 6.4 Docker fallback

Sandcovery requires network access, an API key and provider credentials. The
project therefore keeps a local Docker sandbox as the offline and
no-credential fallback.

> **Security consequence.** The backend container does not mount the Docker
> socket. The Docker fallback cannot be implemented by giving the API container
> `/var/run/docker.sock`. It must run as a separate, explicitly scoped worker (for
> example a Compose profile with a dedicated sandbox service) or be executed on
> the host by a developer-only script. The API talks to that worker through a
> narrow port, never through Docker itself.

A sandbox run must always have: a TTL, a CPU/memory cap, a network policy, no
host mounts, no inherited environment and an explicit teardown in a `finally`
path. Snapshots are optional and must be treated as untrusted artifacts.

## 7. Proposed boundaries and ports

No code is created in Phase 01.7. The following interfaces describe intent for
later phases.

```text
Presentation (REST)
        |
        v
Application
  ports/
    LLMPort                 structured generation, model routing
    AgentRuntimePort        run a turn, create/load a session
    ToolCatalogPort         list allowed tools, invoke with a scoped context
    SandboxPort             create / exec / snapshot / terminate
    SecretProviderPort      resolve credentials at runtime
        ^
        |
Infrastructure
  llm/GeminiLLMAdapter            google-genai
  agents/AdkRuntimeAdapter        ADK App + Runner + session service
  mcp/McpClientAdapter            Streamable HTTP (default), stdio (dev only)
  sandbox/SandcoveryAdapter       hosted router
  sandbox/DockerSandboxAdapter    local fallback worker
  sandbox/ResilientSandboxRouter  primary/fallback policy
```

Rules:

- Domain never imports an AI SDK, MCP client, sandbox client or HTTP library.
- Application owns policy: which agent may call which tool, which model is
  allowed, what requires human approval.
- Infrastructure adapters translate vendor errors into project errors. Vendor
  types do not cross the port boundary.
- Configuration is validated at startup: missing keys disable the integration
  explicitly, they do not crash unrelated endpoints or silently fall back to an
  insecure default.
- The browser never receives a Gemini, MCP or Sandcovery credential.

## 8. Trust boundaries and data flow

```text
Browser (public)
   |  HTTPS, no secrets
   v
CareOps API (authenticated in a later phase)
   |  synthetic incident data only
   +--> Gemini API (egress, key server-side)
   |
   +--> ADK Runner --> MCP client --> MCP servers (internal)
   |                                   |
   |                                   +--> Sandcovery (hosted, provider keys)
   |                                   +--> Docker sandbox worker (local fallback)
   |
   +--> SQLite / domain storage
```

- The outbound Gemini payload contains synthetic incident context, never real
  identifiers.
- MCP servers receive only the scoped context for the current tool call.
- Sandboxes receive no project secrets and no host filesystem.
- Every boundary logs a correlation identifier, not payload contents.
- Egress is deny-by-default outside the approved endpoints.

## 9. Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| TypeScript ADK conflicts with `@google/genai` 3.x | Broken or downgraded frontend build | Use Python ADK only; document the conflict |
| ADK default model is `gemini-2.5-flash` | Unintended model and cost | Set and validate the model explicitly |
| Preview or fast-moving model names change | Runtime failure | Central model allowlist, startup validation, integration test with a fake client |
| Gemini rate limits during demo | Failed agent run | Retry with jitter, circuit breaker, token budgets, request queue |
| Prompt injection through MCP tool output | Unsafe action | Treat output as data, human confirmation, scoped toolsets, schema validation |
| Malicious or compromised stdio MCP server | Host compromise | Pin versions, unprivileged user, env scrubbing, timeouts, no floating `npx` |
| MCP SDK 2.x churn | API breakage | Pin `mcp==2.3.0` and `mcp-types==2.3.0`, contract tests, isolated adapter |
| MCP telemetry gap under `httpx2` | Reduced observability | Add MCP-level spans; do not depend on HTTPX auto-instrumentation |
| Sandcovery unavailable or uncredentialed | No hosted sandbox | Docker fallback worker with the same port contract |
| Docker socket exposure | Full host compromise | Never mount the socket in the API; separate scoped worker only |
| Sandcovery cost overrun | Budget exhaustion | Spend limits, TTL caps, concurrency caps, `deny_all` egress by default |
| Vendor lock-in | Expensive migration | Ports and adapters; vendor types confined to Infrastructure |
| Telemetry leakage | Sensitive data in logs | Redaction, structured logging, no prompt/response bodies by default |
| CI cost and flakiness from E2E with external services | Slow or failing pipeline | Keep external integrations behind fakes in CI; run live smoke tests manually or in a gated job |

## 10. Open questions for later phases

1. Exact ADK + FastAPI + Starlette versions that coexist with the current
   backend lockfile after a real install and full test run.
2. Whether ADK sessions live in the existing SQLite database or a separate file;
   decide before the first persisted investigation.
3. Which model per agent, and whether structured outputs use Pydantic schemas
   end-to-end.
4. Whether the Docker fallback runs as a Compose profile, a host script or a
   dedicated worker service.
5. Sandcovery plan selection and whether the hackathon demo can rely on hosted
   sandboxes or must use the Docker fallback.
6. Authentication and authorization for the CareOps API, which every external
   integration depends on.
7. Redaction policy for tool arguments, tool results and agent traces.
8. Whether MCP servers are project-owned only or whether any third-party server
   is allowed, and under which review process.

## 11. Sources

All sources were consulted on 2026-12-12.

- Gemini API authentication and keys:
  <https://ai.google.dev/gemini-api/docs/api-key>
- Gemini API models and pricing:
  <https://ai.google.dev/gemini-api/docs/models>
  and <https://ai.google.dev/gemini-api/docs/pricing>
- Gemini structured outputs:
  <https://ai.google.dev/gemini-api/docs/structured-output>
- Gemini rate limits:
  <https://ai.google.dev/gemini-api/docs/rate-limits>
- Gemini API errors:
  <https://ai.google.dev/gemini-api/docs/api-errors>
- Gemini troubleshooting:
  <https://ai.google.dev/gemini-api/docs/troubleshooting>
- ADK documentation:
  <https://google.github.io/adk-docs/>
- ADK runtime:
  <https://google.github.io/adk-docs/runtime/>
- ADK sessions:
  <https://google.github.io/adk-docs/sessions/session/>
- ADK MCP tools:
  <https://google.github.io/adk-docs/tools-custom/mcp-tools/>
- MCP specification `2026-07-28`:
  <https://modelcontextprotocol.io/specification/2026-07-28>
- MCP security best practices:
  <https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices>
- MCP local server security:
  <https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security>
- MCP Python SDK:
  <https://py.sdk.modelcontextprotocol.io/>
- MCP Python SDK v2 changes:
  <https://py.sdk.modelcontextprotocol.io/whats-new/>
- Sandcovery documentation:
  <https://www.sandcovery.com/docs>
- PyPI metadata:
  <https://pypi.org/pypi/google-genai/json>,
  <https://pypi.org/pypi/google-adk/json>,
  <https://pypi.org/pypi/mcp/json>,
  <https://pypi.org/pypi/sandcovery/json>
