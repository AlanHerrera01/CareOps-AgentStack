-- 0002_incidents.sql
-- Synthetic incidents and their affected services.

CREATE TABLE incidents (
    id TEXT NOT NULL PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT NOT NULL,
    status TEXT NOT NULL,
    reported_by TEXT NOT NULL,
    detected_at TEXT NOT NULL,
    started_at TEXT NOT NULL,
    resolved_at TEXT NULL,
    synthetic INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CONSTRAINT synthetic_required CHECK (synthetic = 1),
    CONSTRAINT resolved_timestamp_consistency CHECK (
        (status = 'resolved' AND resolved_at IS NOT NULL)
        OR (status <> 'resolved' AND resolved_at IS NULL)
    )
);

CREATE INDEX ix_incidents_status ON incidents (status);
CREATE INDEX ix_incidents_detected_at ON incidents (detected_at);

CREATE TABLE incident_services (
    incident_id TEXT NOT NULL REFERENCES incidents (id),
    service_id TEXT NOT NULL REFERENCES services (id),
    impact TEXT NOT NULL,
    added_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    CONSTRAINT pk_incident_services PRIMARY KEY (incident_id, service_id)
);

CREATE INDEX ix_incident_services_service ON incident_services (service_id);
