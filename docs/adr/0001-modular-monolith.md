# ADR 0001 — Modular monolith for Phase 01

- Status: Accepted
- Date: 2026-12-13

## Context

CareOps AI needs a working, reviewable foundation for an AWS hackathon in a short
time. The product will eventually coordinate six agents, but Phase 01 must prove
the technical base: a health contract, a bilingual interface, reproducible local
containers and automated quality gates.

A distributed architecture (separate services per agent, message broker, event
store) would multiply failure modes and deployment work before any agent behavior
exists. It would also make it harder to demonstrate that the core is correct.

## Decision

Build one deployable backend (FastAPI) and one static frontend, organized as a
**modular monolith**:

- one backend process with explicit internal layers;
- one frontend bundle served by nginx;
- clear module boundaries that can be extracted later if a component truly needs
  independent scaling or availability.

The module boundaries are architectural, not physical. Extraction remains an
option, not a requirement.

## Consequences

### Positive

- Single command to run the whole system.
- One CI pipeline, one image per tier, minimal operational surface.
- Easier to enforce and review the dependency rule inside one repository.

### Negative / accepted trade-offs

- The backend scales as a unit in Phase 01.
- Future agents share a process; long-running work must not block the API.
- Extraction will require revisiting state ownership and contracts.

## Alternatives considered

- Microservices per agent: rejected for Phase 01 due to operational overhead.
- Serverless functions per endpoint: rejected because the hackathon needs a
  simple, reproducible local Docker Compose demonstration.
