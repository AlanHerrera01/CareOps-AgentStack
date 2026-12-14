"""Versioned SQL migrations for the SQLite database.

The project uses small, explicit SQL migrations instead of a full migration
framework. Each file is applied once inside its own transaction and recorded in
``schema_migrations``.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.domain.shared.time import utc_now

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"

_MIGRATION_PATTERN = re.compile(r"^(?P<version>\d{4}_[a-z0-9_]+)\.sql$")

_SCHEMA_MIGRATIONS_DDL = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT NOT NULL PRIMARY KEY,
    applied_at TEXT NOT NULL
)
"""


class MigrationError(Exception):
    """Raised when migrations cannot be discovered or applied safely."""

    code = "migration_error"


@dataclass(frozen=True, slots=True)
class Migration:
    """One versioned SQL migration file."""

    version: str
    path: Path

    @property
    def sql(self) -> str:
        """Return the migration SQL."""
        return self.path.read_text(encoding="utf-8")


def discover_migrations(directory: Path | None = None) -> tuple[Migration, ...]:
    """Discover migration files in version order."""
    base = directory or MIGRATIONS_DIR
    if not base.is_dir():
        raise MigrationError(f"Migration directory does not exist: {base}")

    migrations: list[Migration] = []
    for path in sorted(base.iterdir(), key=lambda candidate: candidate.name):
        if not path.is_file() or path.suffix != ".sql":
            continue
        match = _MIGRATION_PATTERN.match(path.name)
        if match is None:
            raise MigrationError(f"Invalid migration file name: {path.name}")
        migrations.append(Migration(version=match.group("version"), path=path))

    if not migrations:
        raise MigrationError(f"No migrations found in {base}")
    return tuple(migrations)


def apply_migrations(
    engine: Engine,
    migrations: tuple[Migration, ...] | None = None,
) -> tuple[str, ...]:
    """Apply pending migrations and return the versions applied in this call."""
    selected = migrations if migrations is not None else discover_migrations()
    _require_unique_versions(selected)
    if not selected:
        raise MigrationError("No migrations were provided.")

    with engine.begin() as connection:
        connection.exec_driver_sql(_SCHEMA_MIGRATIONS_DDL)
        applied = set(connection.exec_driver_sql("SELECT version FROM schema_migrations").scalars())

    newly_applied: list[str] = []
    for migration in selected:
        if migration.version in applied:
            continue
        statements = _split_statements(migration.sql)
        with engine.begin() as connection:
            for statement in statements:
                connection.exec_driver_sql(statement)
            connection.execute(
                text(
                    "INSERT INTO schema_migrations (version, applied_at) "
                    "VALUES (:version, :applied_at)"
                ),
                {"version": migration.version, "applied_at": utc_now().isoformat()},
            )
        newly_applied.append(migration.version)

    return tuple(newly_applied)


def _require_unique_versions(migrations: tuple[Migration, ...]) -> None:
    versions = [migration.version for migration in migrations]
    if len(set(versions)) != len(versions):
        raise MigrationError("Duplicate migration versions were provided.")


def _split_statements(sql: str) -> tuple[str, ...]:
    statements = tuple(part.strip() for part in sql.split(";") if part.strip())
    if not statements:
        raise MigrationError("A migration file contains no SQL statements.")
    return statements
