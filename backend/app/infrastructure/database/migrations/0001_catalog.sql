-- 0001_catalog.sql
-- Synthetic service catalog: services, dependency edges and workflows.

CREATE TABLE services (
    id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL,
    tier TEXT NOT NULL,
    owner_team TEXT NOT NULL,
    status TEXT NOT NULL,
    synthetic INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CONSTRAINT synthetic_required CHECK (synthetic = 1)
);

CREATE INDEX ix_services_tier ON services (tier);
CREATE INDEX ix_services_kind ON services (kind);
CREATE INDEX ix_services_status ON services (status);

CREATE TABLE service_dependencies (
    id TEXT NOT NULL PRIMARY KEY,
    source_service_id TEXT NOT NULL REFERENCES services (id),
    target_service_id TEXT NOT NULL REFERENCES services (id),
    kind TEXT NOT NULL,
    critical INTEGER NOT NULL,
    description TEXT NOT NULL,
    CONSTRAINT no_self_edge CHECK (source_service_id <> target_service_id),
    CONSTRAINT uq_service_dependencies_edge
        UNIQUE (source_service_id, target_service_id, kind)
);

CREATE INDEX ix_service_dependencies_source
    ON service_dependencies (source_service_id);
CREATE INDEX ix_service_dependencies_target
    ON service_dependencies (target_service_id);

CREATE TABLE workflows (
    id TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    criticality TEXT NOT NULL
);

CREATE TABLE workflow_services (
    workflow_id TEXT NOT NULL REFERENCES workflows (id),
    service_id TEXT NOT NULL REFERENCES services (id),
    position INTEGER NOT NULL,
    CONSTRAINT pk_workflow_services PRIMARY KEY (workflow_id, service_id),
    CONSTRAINT non_negative_position CHECK (position >= 0),
    CONSTRAINT uq_workflow_services_position UNIQUE (workflow_id, position)
);

CREATE INDEX ix_workflow_services_service ON workflow_services (service_id);
