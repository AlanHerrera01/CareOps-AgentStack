# ADR-0001: Monorepo with Clean Architecture boundaries

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Architecture overview](../architecture/overview.md), [Repository structure](../architecture/repository-structure.md)

## Context

The project includes a web client, a Python API, an agent layer, MCP servers, a
synthetic simulator and sandbox definitions. They share contracts and evolve
together during a short hackathon. Splitting them into separate repositories or
services would add coordination cost, duplicated tooling and deployment
complexity before there is a proven need.

At the same time, mixing framework code, AI SDK calls and domain rules in one
package would make the system hard to test and unsafe to extend.

## Decision

Use a single monorepo with a modular monolith backend and strict Clean
Architecture boundaries:

```text
Presentation -> Application -> Domain
Infrastructure -> Application -> Domain
Agents -> Application -> Domain
```

- Domain contains entities, value objects, invariants and domain exceptions. It
  imports nothing outside the standard library.
- Application defines ports and use cases. It may import Domain only.
- Infrastructure implements ports for the database, Gemini, ADK, MCP and
  sandboxes. Vendor types do not cross the port boundary.
- Presentation exposes HTTP contracts and depends on Application.
- `agents/` is a separate boundary that consumes Application ports and scoped
  tools; it does not bypass domain rules.
- Frontend code is organized by feature, with transport, state and presentation
  separated.

The frontend and backend remain independently buildable and deployable from the
same repository.

## Consequences

### Positive

- One clone, one issue tracker, one CI configuration and one review process.
- Contracts and documentation change atomically with the code.
- Domain and policy are testable without FastAPI, Gemini or Docker.
- A later split into services is possible because boundaries already exist.

### Negative / trade-offs

- A monorepo can hide accidental coupling if review is weak.
- Tooling must handle two runtimes and separate dependency graphs.
- Boundary enforcement depends on discipline until architecture tests exist.

### Follow-up

- Add import-boundary tests when the real packages are created.
- Keep vendor types confined to Infrastructure.
- Revisit the split only if deployment or team scaling requires it.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Separate repositories | Too much overhead for a short project; shared contracts would drift |
| Microservices from day one | Premature distributed complexity, harder demo and CI |
| Flat backend package | Fast to start, but domain and vendor code become entangled |
| Heavy DDD framework | Unnecessary ceremony for the current scope |

## References

- [Architecture overview](../architecture/overview.md)
- [Repository structure](../architecture/repository-structure.md)
- [Requirements](../requirements/requirements.md)
