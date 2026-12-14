"""SQLite engine creation and connection hardening."""

from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Connection, Engine, make_url
from sqlalchemy.pool import StaticPool

from app.core.config import Settings


class DatabaseConfigurationError(Exception):
    """Raised when the configured database cannot be used safely."""

    code = "database_configuration_error"


def create_database_engine(settings: Settings) -> Engine:
    """Create a hardened SQLite engine for the configured database URL."""
    url = make_url(settings.database_url)
    if url.get_backend_name() != "sqlite":
        raise DatabaseConfigurationError("Only SQLite databases are supported.")

    is_memory = url.database in (None, "", ":memory:")
    if not is_memory and url.database is not None:
        Path(url.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)

    options: dict[str, Any] = {
        "echo": settings.database_echo,
        "connect_args": {"check_same_thread": False},
    }
    if is_memory:
        options["poolclass"] = StaticPool

    engine = create_engine(settings.database_url, **options)
    event.listen(engine, "connect", _configure_sqlite)
    event.listen(engine, "begin", _begin_transaction)
    return engine


def _configure_sqlite(dbapi_connection: Any, _connection_record: Any) -> None:
    """Enforce foreign keys and bounded lock waits on every connection.

    The stdlib SQLite driver opens implicit transactions only for DML, which
    means DDL would silently autocommit. Disabling its transaction handling and
    emitting an explicit ``BEGIN`` (see ``_begin_transaction``) makes every
    SQLAlchemy transaction, including migrations, genuinely atomic.
    """
    dbapi_connection.isolation_level = None
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.execute("PRAGMA journal_mode=WAL")
    finally:
        cursor.close()


def _begin_transaction(connection: Connection) -> None:
    """Open an explicit transaction so DDL statements can be rolled back."""
    connection.exec_driver_sql("BEGIN")
