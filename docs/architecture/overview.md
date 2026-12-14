# CareOps AI · Arquitectura para la Hackathon AWS desde Cero 2026

La [arquitectura AWS](aws.md) distingue la ejecución local de los servicios previstos en la nube. La [demo](../hackathon/recorrido.md) ejecuta el flujo de incidentes, agentes simulados y aprobaciones en el navegador. FastAPI expone consultas de lectura sobre SQLite. El diseño de referencia que sigue incluye componentes futuros como servidores MCP, autenticación y entornos de ensayo aislados.

## 1. Architectural principles

1. **Dependencies point inward.** Presentation and Infrastructure depend on
   Application; Application depends on Domain. Domain depends on nothing outside
   the standard library.
2. **The model proposes, code decides.** LLM output is untrusted input. Policy,
   authorization and state transitions are deterministic code.
3. **Humans own state-changing actions.** An approval record is required before
   any action that changes a simulated system.
4. **One backend owns integrations.** The browser never calls Gemini, MCP
   servers or Sandcovery directly.
5. **Everything is auditable.** Evidence, hypotheses, approvals, executions and
   verification are persisted with correlation identifiers.
6. **Least privilege everywhere.** Agents get scoped toolsets, sandboxes get
   TTL and egress limits, containers run non-root without the Docker socket.
7. **Fail explicitly.** Missing credentials disable a capability; they never
   trigger an insecure fallback.

## 2. System context

```text
                        +---------------------------+
                        |        Operator           |
                        |  (browser, ES/EN UI)      |
                        +-------------+-------------+
                                      |
                                      | HTTPS, public config only
                                      v
+---------------------------+   +---------------------+   +---------------------+
|  CareOps web client       |-->|  CareOps API        |-->|  Gemini API         |
|  React + Vite + i18n      |   |  FastAPI + ADK      |   |  structured output  |
+---------------------------+   +----------+----------+   +---------------------+
                                           |
                              +------------+------------+
                              |                         |
                              v                         v
                   +---------------------+   +---------------------+
                   |  MCP servers        |   |  Sandbox provider   |
                   |  scoped tools       |   |  Sandcovery / Docker|
                   +----------+----------+   +---------------------+
                              |
                              v
                   +---------------------+
                   | Synthetic services  |
                   | catalog, logs, probes|
                   +---------------------+
```

Trust boundaries are described in
[`docs/security/threat-model.md`](../security/threat-model.md). Integration
versions and vendor constraints are recorded in
[`external-integrations.md`](external-integrations.md).

## 3. Containers

| Container | Responsibility | Current state | Planned |
| --- | --- | --- | --- |
| Web client | Operator experience, timeline, impact graph, approvals | Shell, health card, i18n | Incident workspace, live events, reports |
| API | REST contracts, orchestration, policy, persistence, agent runtime | Health and read-only catalog/incident endpoints | Incident creation, ADK runtime, MCP client, sandbox adapter |
| MCP server | Exposes scoped tools over Streamable HTTP | Not present | Read-only evidence tools and sandbox controls |
| Simulator | Synthetic services, logs, metrics and probes | Not present | Deterministic demo scenario |
| Sandbox worker | Executes approved synthetic actions | Not present | Sandcovery adapter and Docker fallback |
| SQLite | Domain records, investigation state, audit | Catalog and incident tables, deterministic seed | Investigation, evidence, approval and audit tables |

The web client and API are the only containers in the current Compose stack. The
target topology adds the MCP server and simulator as internal services on the
same bridge network; the sandbox worker is separate because it needs a controlled
execution boundary.

## 4. Backend layers

```text
presentation/                  HTTP, schemas, middleware
    api/                       versioned routers and dependency aliases
    schemas/                   request/response contracts
    mappers.py                 domain-to-response mapping
    middleware/                error envelope, request context

application/                   use cases, ports, coordination
    ports/                     repository, LLM, agent runtime, tools, sandbox
    use_cases/                 catalog and incident reads; later investigations
    pagination.py              opaque keyset cursor helpers
    services/                  policy, planning, audit, redaction

domain/                        entities, value objects, invariants
    catalog/                   service catalog, dependencies and workflows
    incidents/                 incident lifecycle and affected services
    investigations/            evidence, hypotheses, impact, plans
    actions/                   actions, approvals, validation
    verification/              verification reports

infrastructure/                vendor adapters
    database/                  SQLAlchemy engine, migrations
    repositories/              domain repository implementations
    llm/                       Gemini adapter
    agents/                    ADK runtime adapter
    mcp/                       MCP client adapter
    sandbox/                   Sandcovery and Docker adapters
    security/                  secret resolution, redaction

agents/                        agent definitions and prompts
core/                          settings, logging, errors
composition.py                 HTTP composition root
main.py                        application factory
```

`agents/` is a boundary, not a layer escape hatch. Agent code consumes
Application ports and scoped tools. It does not import Infrastructure
implementations and does not bypass domain invariants.

### Dependency rules

| From | Allowed to import |
| --- | --- |
| Domain | Standard library only |
| Application | Domain |
| Infrastructure | Application, Domain |
| Presentation | Application, Domain |
| Composition root | Application, Infrastructure |
| Agents | Application, Domain |
| Core | Standard library and framework configuration only |

Presentation routers and schemas never import `app.infrastructure` directly.
`app/composition.py` is the single composition root that builds request-scoped
adapters; `app/main.py` creates the process-wide engine and composes the
application factory. Cross-layer imports in the opposite direction are
prohibited. Circular imports are prohibited. Architecture tests will enforce
these rules when the packages receive more code.

## 5. Request and run flows

### 5.1 Current health flow

```text
Browser -> GET /api/v1/health -> router -> health schema -> JSON
                                     |
                                     +-> JSON log with request context
```

CORS allows only configured origins and `GET`. Unexpected failures return the
safe error envelope `{ "error": { "code", "message" } }`.

### 5.2 Current read-only catalog and incident flow

```text
Browser -> GET /api/v1/catalog/services?tier=critical&limit=20
              |
              v
        Router (HTTP parsing only)
              |
              v
        ListServices use case -> CatalogRepository port
              |                        |
              |                        v
              |                 SQLAlchemy adapter -> SQLite
              v
        opaque cursor + Page[Service]
              |
              v
        response mapper -> Pydantic contract -> JSON
```

Every request opens one short-lived session. Reads never write, apply migrations
or seed data. Expected failures are translated to stable codes: `400` for invalid
filters or cursors, `404` for unknown resources, `422` for schema validation and
`503` when the database schema is not available. The still-planned investigation
flow builds on the same ports.

### 5.3 Planned investigation flow

```text
Operator -> POST /incidents/{id}/investigations
              |
              v
        StartInvestigation use case
              |
              +--> create investigation + audit event
              +--> create ADK session
              +--> return 202 + investigation id
              |
              v
        Orchestrator agent (background)
              |
              +--> Diagnostic ---> MCP evidence tools
              +--> Impact ------> catalog + dependency tools
              +--> Recovery ----> plan proposal (no execution)
              |
              v
        Plan persisted, status = awaiting_approval
              |
Operator -> POST /actions/{id}/approve
              |
              v
        Approval recorded, status = approved
              |
Operator -> POST /actions/{id}/execute  (Idempotency-Key)
              |
              v
        Sandbox adapter executes synthetic action
              |
              +--> Validation agent checks observed result
              +--> Verification agent reviews evidence
              |
              v
        Report + audit trail, status = resolved or failed
```

The Orchestrator never calls a state-changing tool. It delegates to the Recovery
agent to propose, and to deterministic use cases to execute.

## 6. Frontend architecture

La [vista de conexión](../../frontend/public/conexion.html) usa la ruta relativa `/api/v1` a través de Nginx. En la aplicación React, el simulador funciona en la sesión y la vista de lectura utiliza el cliente de la API. El esquema siguiente describe la organización prevista para el cliente completo.

```text
src/app            shell, providers, routing
src/features       incident workspace, timeline, impact graph, approvals, report
src/services       typed API clients
src/hooks          data fetching, SSE subscription, language
src/components     shared primitives and shadcn/ui
src/locales        en/ and es/ resources
src/types          shared contracts
```

- The React API client uses `VITE_API_BASE_URL`.
- No Gemini, MCP or Sandcovery credential or endpoint is exposed to the browser.
- Server state and UI state stay separate; transport calls live in `services/`.
- React Flow renders the service dependency graph; Recharts renders the timeline
  and impact trends.
- The React interface supports Spanish and English. The standalone catalog view is in Spanish and preserves service names from the API.

## 7. Data and persistence

Target entities and invariants are described in
[`data-model.md`](data-model.md). Persistence rules:

- SQLite for local and demo deployments; SQLAlchemy for access; versioned SQL
  migrations are applied by the `careops-db` command, not by the API process.
  The API opens read-only sessions and returns `503 unavailable` when the schema
  has not been prepared.
- Domain repositories are defined in Application and implemented in
  Infrastructure with SQLAlchemy sessions.
- The synthetic catalog is seeded deterministically and can be refreshed without
  duplicating rows.
- Audit events are append-only. Corrections are new events, never updates.
- Agent sessions are runtime state and are separated from domain tables until a
  migration and retention policy exists.
- Deleting an incident deletes or anonymizes its synthetic evidence only in
  development; demo data is reseeded deterministically.

## 8. Cross-cutting concerns

| Concern | Approach |
| --- | --- |
| Configuration | `CAREOPS_` prefix, Pydantic settings, startup validation |
| Secrets | Server-side only, resolved through a secret provider port |
| Logging | Structured JSON, correlation identifiers, redaction |
| Errors | Stable codes, safe messages, no stack traces or payloads |
| API versioning | `/api/v1`, additive changes, documented deprecations |
| Time | UTC, RFC 3339, explicit timestamps |
| Identifiers | UUIDs for external contracts |
| i18n | i18next resources, persisted language |
| Accessibility | Semantic HTML, keyboard paths, focus states |
| Observability | Health, structured logs, agent spans, audit trail |
| Cost control | Model allowlist, token budgets, TTL, concurrency limits |

## 9. Deployment topology

### Local development

```text
Host: Vite dev server (5173)
Host: uvicorn (8000)
Host: pytest, Vitest, Playwright
Docker: optional Compose stack (8080 frontend, 8000 backend)
```

### Demo and CI

```text
docker compose
  frontend  nginx unprivileged, read-only, 127.0.0.1:8080
  backend   uvicorn, non-root, read-only, 127.0.0.1:8000
```

### Proposed extensions for AWS

See the [AWS deployment proposal](aws.md) for EC2 hosting and managed services. MCP and simulator workers would remain internal.

Design constraints:

- Published ports bind to loopback.
- No container is privileged, mounts the Docker socket or receives secrets in
  the image.
- The backend reaches external services over egress; sandboxes never receive
  project secrets.
- The Docker fallback sandbox runs as a separate worker, not inside the API
  container.

## 10. Quality attributes

| Attribute | Design response |
| --- | --- |
| Safety | Approval gate, scoped tools, sandbox-only execution |
| Security | Trust boundaries, redaction, least privilege, no browser secrets |
| Reliability | Idempotent actions, bounded retries, explicit failure states |
| Auditability | Append-only events, evidence references, verification report |
| Testability | Ports and adapters, fake LLM and fake tools in unit tests |
| Performance | Read models, pagination, bounded agent context |
| Portability | Python/Node pinning, container images, SQLite default |
| Maintainability | Clean boundaries, typed contracts, ADRs |
| Demo resilience | Seed data, offline fallback, deterministic scenario |

## 11. Risks to the architecture

| Risk | Architectural response |
| --- | --- |
| LLM hallucination drives an unsafe action | Deterministic policy and approval outside the model |
| Tool output injects instructions | Treat results as data; validate schemas; no implicit delegation |
| Sandbox escape | Separate worker, TTL, egress policy, no host mounts |
| Vendor lock-in | Ports and adapters; vendor types confined to Infrastructure |
| Agent sprawl | Fixed six-agent catalog with explicit tool scopes |
| Unbounded cost | Model allowlist, token budget, per-run limits |
| Brittle demo | Seeded synthetic scenario and offline adapters |

## 12. Related documents

- [Requirements](../requirements/requirements.md)
- [Agent architecture](agent-architecture.md)
- [Data model](data-model.md)
- [External integrations](external-integrations.md)
- [API contract](../api/api-contract.md)
- [Threat model](../security/threat-model.md)
- [ADRs](../adr/README.md)
- [Demo plan](../hackathon/recorrido.md)
