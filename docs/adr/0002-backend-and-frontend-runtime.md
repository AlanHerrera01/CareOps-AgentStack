# ADR-0002: Python/FastAPI backend and React/Vite frontend

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Architecture overview](../architecture/overview.md), [External integrations](../architecture/external-integrations.md)

## Context

CareOps AI needs a backend that can host an agent runtime, call Gemini, speak
MCP, persist investigation state and enforce policy. It needs a frontend that can
render a live timeline, a dependency graph and approval flows in two languages.

The chosen stack for the hackathon is fixed: Python 3.12, FastAPI, Pydantic,
SQLAlchemy, SQLite and HTTPX on the backend; React, TypeScript, Vite, Tailwind,
shadcn/ui, i18next, Lucide, React Flow and Recharts on the frontend.

## Decision

- Backend: Python 3.12 with FastAPI, Pydantic v2, SQLAlchemy, SQLite and HTTPX.
- Agent runtime: Python ADK inside the backend process (see ADR-0007).
- Frontend: React 19 with TypeScript, Vite, Tailwind and shadcn/ui.
- Visualization: React Flow for the service dependency graph, Recharts for
  timeline and trend charts.
- Internationalization: i18next with complete English and Spanish resources.
- The frontend is a static SPA served by nginx in the demo stack.
- The backend is the only component that talks to Gemini, MCP or sandboxes.

## Consequences

### Positive

- One language for backend, agents and tooling reduces context switching.
- Pydantic models serve both API contracts and structured agent outputs.
- FastAPI generates OpenAPI and validates requests with the same types.
- React Flow and Recharts fit the intended operational UI without custom
  rendering engines.
- The SPA is simple to build, cache and serve from a hardened nginx image.

### Negative / trade-offs

- Python and Node must both be installed and pinned.
- The SPA needs an explicit API base URL at build time and a matching CSP.
- React Flow and Recharts add bundle weight; routes must be code-split if needed.
- SQLite is appropriate for the demo but not for concurrent production writes.

### Follow-up

- Keep frontend contracts typed and tested against the API.
- Introduce code splitting if the bundle grows beyond the demo budget.
- Revisit the database if multi-user concurrency becomes real.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Django backend | Heavier conventions and less direct fit for async agents |
| Node backend with TypeScript ADK | TypeScript ADK conflicts with the current `@google/genai` line |
| Next.js frontend | Server rendering adds deployment and CSP complexity without a need |
| GraphQL API | More flexibility than the small, explicit contract requires |
| D3 for graphs | React Flow provides the needed interaction model faster |

## References

- [Architecture overview](../architecture/overview.md)
- [External integrations](../architecture/external-integrations.md)
- [API contract](../api/api-contract.md)
