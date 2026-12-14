# ADR-0013: SQLite persistence with explicit SQL migrations

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Data model](../architecture/data-model.md), [Repository structure](../architecture/repository-structure.md), [ADR-0004: Configuration, logging and errors](0004-configuration-logging-and-errors.md)

## Context

Phase 01.9 introduces persistence for the synthetic service catalog and incident
records. The demo uses SQLite, runs on a laptop and must be reproducible: the same
database must be derivable from the repository without manual steps or hidden
state.

The project needs schema evolution that is auditable during the hackathon. A full
migration framework adds dependencies, generated files and operational concepts
that are larger than the schema itself. At the same time, DDL must be genuinely
atomic: the stdlib SQLite driver opens implicit transactions only for DML, so a
failed migration could otherwise leave half-created tables behind.

## Decision

- Use SQLAlchemy 2.1.10 for ORM mappings and repository adapters.
- Keep domain entities framework-free. Repository ports live in
  `app/application/ports/`; SQLAlchemy implementations live in
  `app/infrastructure/repositories/`.
- Store the schema in ordered SQL files named `NNNN_<name>.sql` under
  `app/infrastructure/database/migrations/`.
- Track applied versions in `schema_migrations`. Each migration runs in its own
  transaction and is recorded only after all of its statements succeed.
- Set `isolation_level = None` on pysqlite connections and emit an explicit
  `BEGIN` from a SQLAlchemy `begin` event so DDL can be rolled back.
- Enable `PRAGMA foreign_keys = ON` and `PRAGMA busy_timeout = 5000` on every
  connection. Use WAL journaling for file-backed databases and a static pool for
  in-memory databases.
- Validate that `CAREOPS_DATABASE_URL` is a SQLite URL in settings. Do not open a
  database from the API process in this phase.
- Expose an idempotent `careops-db` console command that applies pending
  migrations and seeds the deterministic synthetic catalog.
- Seed fixed UUIDv5 identifiers so reseeding refreshes rows instead of
  duplicating them.
- Keep database files outside Git (`.gitignore` already covers `*.db`,
  `*.sqlite` and `data/`).

## Consequences

### Positive

- The schema is small, reviewable and versioned in the repository.
- Failed migrations roll back completely, including created tables and indexes.
- Database preparation is an explicit, scriptable step with a JSON summary.
- Domain and application layers remain independent of SQLAlchemy and SQLite.
- Deterministic seeds make demos and tests repeatable.

### Negative / trade-offs

- The runner supports only the simple SQL features the project uses. It is not a
  general-purpose migration framework.
- Developers must remember to add a new migration file for schema changes and
  must not edit an applied migration.
- SQLite-specific transaction handling needs a documented workaround.
- The API does not create the database automatically, so a fresh environment
  must run `careops-db` before features that read persistence.

### Follow-up

- Add migration checks to CI against a temporary database.
- Revisit the runner if the schema grows beyond what ordered SQL files can
  express safely.
- Introduce use cases and API endpoints that consume the repository ports.
- Add append-only audit tables in the phase that implements investigation
  history.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Alembic | More dependency and generated-file surface than the current schema justifies |
| `Base.metadata.create_all()` | No version history and no safe evolution path |
| Run migrations automatically on API startup | Couples process startup to schema changes and complicates read-only or multi-instance deployment |
| One shared SQL script | Cannot track partial application or roll back a single version |
| JSON files as the database | Loses relational constraints, indexes and transactional guarantees |

## References

- [Data model](../architecture/data-model.md)
- [Repository structure](../architecture/repository-structure.md)
- [Requirements](../requirements/requirements.md)
- [ADR-0006: Quality gates and E2E](0006-quality-gates-and-e2e.md)
- [README](../../README.md)
