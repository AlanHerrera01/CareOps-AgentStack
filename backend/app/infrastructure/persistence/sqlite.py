"""SQLite adapter for the synthetic service catalog and incident read model."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from app.application.ports.repositories import IncidentPage, IncidentQuery
from app.domain.incidents.models import (
    Criticality,
    Evidence,
    EvidenceKind,
    EvidenceSource,
    Incident,
    IncidentStatus,
    ServiceNode,
    ServiceTier,
    Severity,
)
from app.infrastructure.persistence.seed import (
    SEED_INCIDENTS,
    SEED_SERVICES,
    SEED_VERSION,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS services (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    tier INTEGER NOT NULL CHECK (tier IN (1, 2, 3)),
    criticality TEXT NOT NULL CHECK (criticality IN ('critical', 'high', 'medium', 'low')),
    description TEXT NOT NULL,
    depends_on TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS incidents (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low')),
    status TEXT NOT NULL CHECK (status IN ('open', 'investigating', 'mitigated', 'resolved')),
    started_at TEXT NOT NULL,
    detected_at TEXT NOT NULL,
    owner TEXT NOT NULL,
    affected_service_ids TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,
    observed_at TEXT NOT NULL,
    source TEXT NOT NULL CHECK (source IN ('logs', 'metrics', 'changes', 'health')),
    kind TEXT NOT NULL CHECK (kind IN ('change', 'symptom', 'metric', 'probe')),
    summary TEXT NOT NULL,
    detail TEXT NOT NULL,
    confidence REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1)
);

CREATE INDEX IF NOT EXISTS evidence_incident_idx ON evidence (incident_id, observed_at);
CREATE INDEX IF NOT EXISTS incidents_severity_idx ON incidents (severity);
CREATE INDEX IF NOT EXISTS incidents_status_idx ON incidents (status);
"""


def _load_string_list(raw: str) -> tuple[str, ...]:
    loaded: object = json.loads(raw)
    if not isinstance(loaded, list):
        raise ValueError("Stored JSON is not a list.")
    values: list[str] = []
    for item in loaded:
        if not isinstance(item, str):
            raise ValueError("Stored JSON list contains a non-string value.")
        values.append(item)
    return tuple(values)


def _row_to_service(row: sqlite3.Row) -> ServiceNode:
    return ServiceNode(
        id=str(row["id"]),
        name=str(row["name"]),
        tier=ServiceTier(int(row["tier"])),
        criticality=Criticality(str(row["criticality"])),
        description=str(row["description"]),
        depends_on=_load_string_list(str(row["depends_on"])),
    )


def _row_to_evidence(row: sqlite3.Row) -> Evidence:
    return Evidence(
        id=str(row["id"]),
        observed_at=datetime.fromisoformat(str(row["observed_at"])),
        source=EvidenceSource(str(row["source"])),
        kind=EvidenceKind(str(row["kind"])),
        summary=str(row["summary"]),
        detail=str(row["detail"]),
        confidence=float(row["confidence"]),
    )


def _row_to_incident(row: sqlite3.Row, evidence: tuple[Evidence, ...]) -> Incident:
    return Incident(
        id=str(row["id"]),
        code=str(row["code"]),
        title=str(row["title"]),
        summary=str(row["summary"]),
        severity=Severity(str(row["severity"])),
        status=IncidentStatus(str(row["status"])),
        started_at=datetime.fromisoformat(str(row["started_at"])),
        detected_at=datetime.fromisoformat(str(row["detected_at"])),
        owner=str(row["owner"]),
        affected_service_ids=_load_string_list(str(row["affected_service_ids"])),
        evidence=evidence,
    )


def _seed_if_needed(connection: sqlite3.Connection) -> None:
    row = connection.execute("SELECT value FROM meta WHERE key = 'seed_version'").fetchone()
    if row is not None and str(row["value"]) == SEED_VERSION:
        return

    connection.execute("DELETE FROM evidence")
    connection.execute("DELETE FROM incidents")
    connection.execute("DELETE FROM services")

    connection.executemany(
        "INSERT INTO services (id, name, tier, criticality, description, depends_on) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        [
            (
                service.id,
                service.name,
                int(service.tier),
                service.criticality.value,
                service.description,
                json.dumps(list(service.depends_on)),
            )
            for service in SEED_SERVICES
        ],
    )
    connection.executemany(
        "INSERT INTO incidents (id, code, title, summary, severity, status, started_at, "
        "detected_at, owner, affected_service_ids) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                incident.id,
                incident.code,
                incident.title,
                incident.summary,
                incident.severity.value,
                incident.status.value,
                incident.started_at.isoformat(),
                incident.detected_at.isoformat(),
                incident.owner,
                json.dumps(list(incident.affected_service_ids)),
            )
            for incident in SEED_INCIDENTS
        ],
    )
    connection.executemany(
        "INSERT INTO evidence (id, incident_id, observed_at, source, kind, summary, detail, "
        "confidence) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                evidence.id,
                incident.id,
                evidence.observed_at.isoformat(),
                evidence.source.value,
                evidence.kind.value,
                evidence.summary,
                evidence.detail,
                evidence.confidence,
            )
            for incident in SEED_INCIDENTS
            for evidence in incident.evidence
        ],
    )
    connection.execute(
        "INSERT INTO meta (key, value) VALUES ('seed_version', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (SEED_VERSION,),
    )


def _build_where(query: IncidentQuery) -> tuple[str, list[str]]:
    clauses: list[str] = []
    params: list[str] = []

    if query.severity is not None:
        clauses.append("severity = ?")
        params.append(query.severity.value)
    if query.status is not None:
        clauses.append("status = ?")
        params.append(query.status.value)

    search = (query.search or "").strip()
    if search:
        term = f"%{search}%"
        clauses.append(
            "(title COLLATE NOCASE LIKE ? OR summary COLLATE NOCASE LIKE ? "
            "OR code COLLATE NOCASE LIKE ?)"
        )
        params.extend([term, term, term])

    if not clauses:
        return "", params
    return f"WHERE {' AND '.join(clauses)}", params


class SqliteDatabase:
    """Owns the SQLite file and seeds it deterministically at startup."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

    @property
    def path(self) -> Path:
        return self._path

    def initialize(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as connection:
            connection.executescript(_SCHEMA)
            _seed_if_needed(connection)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self._path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def service_catalog_repository(self) -> SqliteServiceCatalogRepository:
        return SqliteServiceCatalogRepository(self)

    def incident_repository(self) -> SqliteIncidentRepository:
        return SqliteIncidentRepository(self)


class SqliteServiceCatalogRepository:
    """Read-only repository for the synthetic service catalog."""

    def __init__(self, database: SqliteDatabase) -> None:
        self._database = database

    def list_services(self) -> tuple[ServiceNode, ...]:
        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT id, name, tier, criticality, description, depends_on "
                "FROM services ORDER BY tier, name"
            ).fetchall()
        return tuple(_row_to_service(row) for row in rows)

    def get_service(self, service_id: str) -> ServiceNode | None:
        with self._database.connect() as connection:
            row = connection.execute(
                "SELECT id, name, tier, criticality, description, depends_on "
                "FROM services WHERE id = ?",
                (service_id,),
            ).fetchone()
        if row is None:
            return None
        return _row_to_service(row)


class SqliteIncidentRepository:
    """Read-only repository for synthetic incidents and their evidence."""

    def __init__(self, database: SqliteDatabase) -> None:
        self._database = database

    def list_incidents(
        self,
        query: IncidentQuery,
        *,
        limit: int,
        offset: int,
    ) -> IncidentPage:
        where_sql, params = _build_where(query)
        with self._database.connect() as connection:
            total_row = connection.execute(
                f"SELECT COUNT(*) AS total FROM incidents {where_sql}",  # noqa: S608
                params,
            ).fetchone()
            rows = connection.execute(
                f"SELECT id, code, title, summary, severity, status, started_at, "  # noqa: S608
                f"detected_at, owner, affected_service_ids FROM incidents {where_sql} "
                f"ORDER BY started_at DESC, id ASC LIMIT ? OFFSET ?",
                [*params, limit, offset],
            ).fetchall()
            evidence_by_incident = self._evidence_for(
                connection,
                [str(row["id"]) for row in rows],
            )

        total = int(total_row["total"]) if total_row is not None else 0
        items = tuple(
            _row_to_incident(
                row,
                evidence_by_incident.get(str(row["id"]), ()),
            )
            for row in rows
        )
        return IncidentPage(items=items, total=total, limit=limit, offset=offset)

    def get_incident(self, incident_id: str) -> Incident | None:
        with self._database.connect() as connection:
            row = connection.execute(
                "SELECT id, code, title, summary, severity, status, started_at, "
                "detected_at, owner, affected_service_ids FROM incidents WHERE id = ?",
                (incident_id,),
            ).fetchone()
            if row is None:
                return None
            evidence_rows = connection.execute(
                "SELECT id, incident_id, observed_at, source, kind, summary, detail, "
                "confidence FROM evidence WHERE incident_id = ? ORDER BY observed_at, id",
                (incident_id,),
            ).fetchall()
        return _row_to_incident(row, tuple(_row_to_evidence(item) for item in evidence_rows))

    def _evidence_for(
        self,
        connection: sqlite3.Connection,
        incident_ids: list[str],
    ) -> dict[str, tuple[Evidence, ...]]:
        if not incident_ids:
            return {}
        placeholders = ", ".join("?" for _ in incident_ids)
        rows = connection.execute(
            "SELECT id, incident_id, observed_at, source, kind, summary, detail, confidence "  # noqa: S608
            f"FROM evidence WHERE incident_id IN ({placeholders}) "
            "ORDER BY observed_at, id",
            incident_ids,
        ).fetchall()
        grouped: dict[str, list[Evidence]] = {}
        for row in rows:
            grouped.setdefault(str(row["incident_id"]), []).append(_row_to_evidence(row))
        return {key: tuple(values) for key, values in grouped.items()}
