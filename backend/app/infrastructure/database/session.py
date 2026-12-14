"""Database handle, session factory and transaction scope."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.infrastructure.database.migrations import apply_migrations


class Database:
    """Owns the SQLAlchemy engine and exposes short-lived sessions."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._session_factory: sessionmaker[Session] = sessionmaker(
            bind=engine,
            expire_on_commit=False,
        )

    @property
    def engine(self) -> Engine:
        """Return the underlying engine."""
        return self._engine

    def session(self) -> Session:
        """Create a new session that the caller must close."""
        return self._session_factory()

    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        """Commit on success, roll back on failure and always close the session."""
        session = self.session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def initialize(self) -> tuple[str, ...]:
        """Apply pending migrations and return the versions applied now."""
        return apply_migrations(self._engine)

    def close(self) -> None:
        """Dispose the engine and its pooled connections."""
        self._engine.dispose()
