# ADR 0002 — Clean Architecture with dependencies pointing inward

- Status: Accepted
- Date: 2026-12-13

## Context

The AI provider is temporary and the AWS target is not yet implemented. Business
rules must survive those changes. If HTTP models, vendor SDKs or AWS clients leak
into the core, every provider migration becomes a rewrite.

## Decision

Organize the backend into four layers:

```text
app/
  domain/          # entities, value objects, policies (no frameworks)
  application/     # use cases, ports, application errors (no frameworks)
  infrastructure/  # provider, AWS and persistence adapters (vendor SDKs)
  presentation/    # FastAPI routes, schemas, middleware
```

Rules:

1. Dependencies point inward: `presentation -> application -> domain`.
2. `infrastructure` implements ports declared by `application`.
3. The domain imports only the Python standard library.
4. The application layer does not import FastAPI, Starlette, AWS SDKs or AI SDKs.
5. Vendor types are translated at the adapter boundary.

The rules are enforced by `backend/tests/test_architecture.py`, which fails the
build if a forbidden import appears in the inner layers.

## Consequences

### Positive

- AI provider and infrastructure swaps do not touch the domain.
- Unit tests for rules and use cases stay fast and framework-free.
- New contributors have a predictable place for every kind of code.

### Negative / accepted trade-offs

- More files and indirection than a single `main.py`.
- Mapping between layers is explicit work.
- Very small features can feel over-structured; the boundaries are intentional.

## Alternatives considered

- Framework-first layout (`routers/`, `models/`): rejected because it couples the
  core to FastAPI and to the current provider.
- Package-by-feature without layers: viable at larger scale, but the dependency
  rule would be harder to verify in Phase 01.
