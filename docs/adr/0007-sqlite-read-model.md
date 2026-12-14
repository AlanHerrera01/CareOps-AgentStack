# ADR 0007 — SQLite read model for the Phase 02 synthetic incident core

- Status: Accepted
- Date: 2026-12-13

## Context

Phase 02 introduces the synthetic incident core: services, incidents and their
evidence timeline. The read-only API and the bilingual UI need a stable dataset
that survives requests and restarts, but the project still forbids AWS resources,
paid services, real patient data and automatic provider fallback.

The dataset is small (eight services and four incidents) and entirely fabricated.
There is no write API, no audit trail and no multi-tenant requirement yet. Adding
a hosted database would introduce credentials, network dependencies and cost
before the domain model is proven.

## Decision

1. Use the Python standard library `sqlite3` module. No ORM or new runtime
   dependency is added.
2. Keep the domain and application layers storage-agnostic. `SqliteDatabase`
   implements the `ServiceCatalogRepository` and `IncidentRepository` ports.
3. Seed deterministically at startup from `SEED_VERSION = "2026-02-phase02-1"`.
   When the stored version differs, the read model is rebuilt from the same seed
   instead of patched.
4. Configure the database through `DATABASE_PATH` (default `data/careops.db`).
   In Docker the adapter writes to `/tmp/careops.db` because the backend
   container runs read-only with a `tmpfs` mount at `/tmp`.
5. Expose the data through read-only endpoints:
   `GET /api/v1/services`, `/services/{id}`, `/incidents` and `/incidents/{id}`.
   Filters and pagination live in the application layer, not in HTTP handlers.
6. Reject `:memory:` and non-database file suffixes at configuration time so the
   adapter never silently loses the dataset.

## Consequences

### Positive

- Zero new runtime dependencies, credentials or cloud spend in Phase 02.
- The repository ports can be implemented later by DynamoDB, Aurora or another
  managed store without changing use cases or HTTP contracts.
- Deterministic seeding makes API and UI tests exact and repeatable.
- The read-only container remains read-only; the database is ephemeral by design.

### Negative / accepted trade-offs

- SQLite is not a production choice for concurrent writes or horizontal scaling.
- The dataset is ephemeral in Compose: restarting the stack reseeds it.
- Schema migration is coarse (version-based reseed), which is acceptable while
  the data is synthetic and read-only.

## Alternatives considered

- SQLAlchemy + Alembic: rejected for Phase 02 because the schema is tiny and the
  extra dependency does not buy anything yet.
- DynamoDB or RDS: rejected because Phase 02 must not create AWS resources or
  incur cost.
- In-memory Python objects only: rejected because the API should exercise a real
  persistence adapter and startup lifecycle.
- Static JSON fixtures served directly: rejected because it would bypass the
  repository ports that later phases need to replace.
