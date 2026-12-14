# ADR-0014: Read-only HTTP API, composition root and cursor pagination

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [API contract](../api/api-contract.md), [Architecture overview](../architecture/overview.md), [ADR-0012: Versioned API](0012-versioned-api-contract.md), [ADR-0013: SQLite persistence](0013-sqlite-persistence-and-migrations.md)

## Context

Phase 01.9 delivered framework-free catalog and incident entities, repository
ports and SQLite adapters, but nothing consumed them over HTTP. The next step is
a small, safe read surface that proves the domain, persistence and API layers fit
together before mutation endpoints, investigations, agents, MCP tools or a
sandbox are introduced.

Two forces shape the design:

1. The HTTP layer must not leak SQLAlchemy, SQL or ORM sessions into controllers,
   and must not construct infrastructure adapters inline.
2. Lists must be deterministic and pageable without requiring clients to know
   internal identifiers or sort keys. The demo dataset is small, but the
   contract should not encourage offset drift.

## Decision

### Read-only contract

- Implement `GET /api/v1/catalog/services`,
  `GET /api/v1/catalog/services/{service_id}`,
  `GET /api/v1/catalog/workflows`,
  `GET /api/v1/incidents` and `GET /api/v1/incidents/{incident_id}`.
- Do not implement `POST /api/v1/incidents` or any mutation in this phase.
- Expose only synthetic fields. Domain entities are mapped to dedicated Pydantic
  response models under `app/presentation/schemas/`; domain objects are never
  serialized directly.
- Return a nested detail envelope for a service (service, outgoing dependencies,
  dependents) and for an incident (incident, affected services).

### Application use cases

- Each operation is an application use case under
  `app/application/use_cases/` that depends only on repository ports.
- Use cases validate limits, filters and cursor shape. They raise
  `InvalidRequest`, `InvalidCursor` or `ResourceNotFound`.
- Routers translate HTTP query parameters into use-case queries and map results
  through `app/presentation/mappers.py`. Routers contain no business rules.

### Composition root

- `app/composition.py` is the single module that imports concrete infrastructure
  adapters for HTTP dependencies. It builds the SQLAlchemy repositories and
  translates storage `OperationalError` into `StorageUnavailable`.
- `app/presentation/api/dependencies.py` declares FastAPI aliases and depends on
  application ports plus the composition factories. Routers and schemas never
  import `app.infrastructure.*`.
- `app/main.py` is the application factory and process-level composition root; it
  creates the SQLAlchemy engine at startup and disposes it at shutdown.

### Cursor pagination

- List endpoints accept `limit` (default 20, maximum 100) and an opaque `cursor`.
- Cursors are versioned, URL-safe base64 encodings of a JSON object with the last
  item's sort key. Clients must treat them as opaque.
- Sort orders are fixed and deterministic:
  - services and workflows: `(name, id)` ascending;
  - incidents: `(detected_at DESC, id ASC)`.
- The use case applies the keyset predicate and builds the next cursor from the
  last visible item only when another item exists.
- Invalid, incomplete, non-versioned or non-string cursor payloads are rejected
  with `400 invalid_request`; clients never receive a stack trace or SQL details.

### Errors and reading persistence

- Normalize application errors, request validation errors, routing errors and
  unexpected failures into `{ "error": { "code", "message" } }`.
- Validation failures return `422 validation_error`; unknown resources return
  `404 not_found`; an unprepared or unavailable database returns
  `503 unavailable`.
- The API opens a short-lived session per request and performs reads only. It
  still does not apply migrations or seed data. `careops-db` remains the explicit
  preparation step.

## Consequences

### Positive

- The read API exercises domain invariants, repository ports, adapters and
  contracts end to end without introducing risky mutations.
- Controllers remain thin and independently testable through fake repositories.
- Cursor pagination stays stable when rows are inserted before the current page.
- The composition root keeps the dependency rule visible and testable.
- Error responses are consistent across handlers, including 404 and 422 paths.
- The frontend can consume a stable read model in a later phase.

### Negative / trade-offs

- Pagination currently filters an already ordered in-memory result set because
  the demo catalog is bounded. A future phase should push the keyset predicate
  into SQL and add an index covering each sort order.
- Cursors are opaque but not signed; they carry no authorization value and a
  forged cursor can only reposition a read within data the caller may already
  read.
- The API does not yet expose mutation, filtering by date for services, or
  investigation summaries.
- Incident creation remains unavailable until a later phase, so a fresh database
  returns an empty incident list.

### Follow-up

- Add `POST /api/v1/incidents` together with idempotency and validation tests.
- Push keyset pagination into repository queries and cover it with query-plan
  tests.
- Add request identifiers and field-level validation details to the error
  envelope.
- Add architecture tests that assert presentation does not import
  `app.infrastructure` and that application does not import adapters.
- Measure read latency against NFR-10 on the demo dataset.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Serialize SQLAlchemy rows or domain entities directly | Couples the public contract to persistence and domain internals |
| Put repository construction in each router | Duplicates wiring and breaks the documented dependency rule |
| Offset pagination | Unstable when rows are inserted or removed between pages |
| Signed cursors | Adds key management and secret handling without protecting data the caller can already read |
| Use a generic repository base class | Hides the small explicit read surface and complicates typing |
| Implement mutations together with reads | Expands the attack surface before approval, audit and idempotency rules exist |

## References

- [API contract](../api/api-contract.md)
- [Architecture overview](../architecture/overview.md)
- [Repository structure](../architecture/repository-structure.md)
- [Data model](../architecture/data-model.md)
- [ADR-0012: Versioned API](0012-versioned-api-contract.md)
- [ADR-0013: SQLite persistence](0013-sqlite-persistence-and-migrations.md)
