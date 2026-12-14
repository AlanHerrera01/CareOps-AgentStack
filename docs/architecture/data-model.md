# CareOps AI · Datos de la Hackathon AWS desde Cero 2026

[Documentación](../README.md) · [Contrato de lectura](../api/api-contract.md) · [Persistencia prevista en AWS](aws.md)

| Origen | Qué contiene | Cómo comprobarlo |
| --- | --- | --- |
| SQLite en Docker | 9 servicios, 10 dependencias y 5 procesos sintéticos | En [Conexión con la API](http://localhost:8080/conexion.html), selecciona **Procesos** y consulta **Registration and scheduling**. Los dos identificadores enlazan con el expediente y la identidad. |
| Sesión del navegador | 24 servicios, casos, aprobaciones y registros del ejercicio | El panel parte de 4 incidentes activos, sube a 6 y baja a 5 al cerrar citas. Reiniciar la demo restaura el escenario inicial. |
| Diseño AWS | DynamoDB para el estado y las decisiones, S3 para los informes | Falta implementar la escritura y comprobar la recuperación de los datos desde otra sesión. |

Todos los registros del ejemplo son sintéticos. Los esquemas de las fases posteriores se conservan como referencia técnica.

## Implementation status (Phase 01.9–01.10)

Sections 3.1–3.5 (`Service`, `ServiceDependency`, `Workflow`, `Incident` and
`IncidentService`) are implemented as framework-free domain entities, persistence
mappings and SQLAlchemy repository adapters. The SQLite schema is created by the
migration runner and populated with a deterministic synthetic catalog.

The read-only API exposes services, dependency context, workflows and incidents
through application use cases. Incident creation and the investigation data model
remain for later phases.

Sections 3.6–3.16 (investigations, evidence, hypotheses, plans, approvals,
executions, validation and verification) remain the target design for later
phases and have no tables yet.

## 1. Modeling principles

- Domain entities own invariants; database constraints provide defense in depth.
- External identifiers are UUIDs; internal integer keys may exist but are not
  exposed by the API.
- Timestamps are UTC. The database stores naive UTC values and the ORM rehydrates
  them as timezone-aware `datetime` objects.
- Flexible evidence payloads are stored as redacted JSON with a schema version.
- Audit records are append-only.
- State transitions are explicit and validated in the domain.
- Deleting demo data is a reseed operation, not a user-facing feature.

## 2. Entity map

```text
Incident 1---* Investigation 1---* Evidence
    |               |                 |
    |               |                 +---* Hypothesis
    |               |                        |
    |               +---1 ImpactAssessment    |
    |               +---1 RecoveryPlan 1---* PlanStep
    |               |                        |
    |               |                        +---1 Approval
    |               |                        +---1 Execution
    |               |                        +---* ValidationResult
    |               +---1 VerificationReport
    |               +---* AuditEvent
    |
    +---* IncidentService ---* Service
                                   |
                                   +---* ServiceDependency
```

## 3. Entities

### 3.1 Service

A synthetic system that participates in clinical or administrative workflows.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | Stable identifier |
| `name` | string | Unique display name |
| `kind` | enum | `ehr`, `lis`, `pacs`, `pharmacy`, `identity`, `network`, `integration`, `database`, `other` |
| `tier` | enum | `critical`, `high`, `medium`, `low` |
| `owner_team` | string | Synthetic team name |
| `status` | enum | `operational`, `degraded`, `partial_outage`, `major_outage` |
| `synthetic` | boolean | Always true in this project |
| `created_at`, `updated_at` | timestamp | UTC |

### 3.2 ServiceDependency

A directed edge in the synthetic dependency graph.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `source_service_id` | UUID | Dependent service |
| `target_service_id` | UUID | Dependency |
| `kind` | enum | `sync`, `async`, `data`, `network` |
| `critical` | boolean | Whether failure blocks the source |
| `description` | string | Short synthetic rationale |

Invariant: no self-edge; the graph must remain acyclic for demo scenarios.

### 3.3 Workflow

A synthetic clinical or administrative process mapped to services. It provides
operational language for impact.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `name` | string | For example "medication order processing" |
| `category` | enum | `clinical`, `administrative`, `diagnostic`, `pharmacy`, `access` |
| `criticality` | enum | `critical`, `high`, `medium`, `low` |
| `service_ids` | UUID[] | Services required by the workflow |

### 3.4 Incident

The anchor record for an investigation.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `title` | string | Synthetic summary |
| `description` | text | Synthetic symptom description |
| `severity` | enum | `sev1`, `sev2`, `sev3`, `sev4` |
| `status` | enum | See incident lifecycle |
| `detected_at`, `started_at` | timestamp | UTC |
| `resolved_at` | timestamp? | Set only after verification |
| `reported_by` | string | Synthetic identity |
| `synthetic` | boolean | Always true |

### 3.5 IncidentService

Associates an incident with affected services and the assessment source.

| Field | Type | Notes |
| --- | --- | --- |
| `incident_id` | UUID | |
| `service_id` | UUID | |
| `impact` | enum | `direct`, `downstream`, `suspect` |
| `added_by` | enum | `operator`, `agent` |
| `created_at` | timestamp | |

### 3.6 Investigation

One orchestrated run for an incident.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `incident_id` | UUID | |
| `status` | enum | See investigation lifecycle |
| `started_at`, `ended_at` | timestamp | |
| `step_budget`, `token_budget` | integer | Per-run limits |
| `steps_used`, `tokens_used` | integer | Monotonic counters |
| `model_summary` | string | Models used, no prompt content |
| `failure_reason` | string? | Machine-readable when `needs_attention` |
| `version` | integer | Optimistic concurrency |

### 3.7 Evidence

A timestamped observation from a tool or operator.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `investigation_id` | UUID | |
| `source` | enum | `logs`, `metrics`, `changes`, `catalog`, `health`, `operator` |
| `observed_at` | timestamp | Source timestamp |
| `summary` | string | Redacted, bounded length |
| `payload` | JSON | Redacted structured detail, schema-versioned |
| `confidence` | enum | `low`, `medium`, `high` |
| `correlation_id` | string | Ties evidence to a run and tool call |

Evidence is immutable after creation. Corrections are new evidence with a
reference to the superseded record.

### 3.8 Hypothesis

A falsifiable explanation.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `investigation_id` | UUID | |
| `statement` | string | Bounded length |
| `confidence` | enum | `low`, `medium`, `high` |
| `rationale` | text | Why the confidence level |
| `status` | enum | `open`, `supported`, `rejected`, `superseded` |
| `supporting_evidence_ids` | UUID[] | At least one when supported |
| `contradicting_evidence_ids` | UUID[] | Preserved, not deleted |
| `created_by` | enum | `agent`, `operator` |

Invariant: a supported hypothesis has at least one supporting evidence record.
A rejected hypothesis keeps its contradiction references.

### 3.9 ImpactAssessment

Operational interpretation of the incident.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `investigation_id` | UUID | Unique |
| `severity` | enum | `sev1`…`sev4` |
| `affected_workflows` | JSON | Workflow ids with impact notes |
| `affected_services` | JSON | Service ids with direct/downstream flag |
| `unknowns` | JSON | Explicit evidence gaps |
| `rationale` | text | Bounded |
| `created_at` | timestamp | |

### 3.10 RecoveryPlan

A proposed sequence of actions. Not executable by itself.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `investigation_id` | UUID | |
| `status` | enum | `draft`, `awaiting_approval`, `partially_approved`, `approved`, `rejected`, `superseded` |
| `overall_risk` | enum | `low`, `medium`, `high`, `critical` |
| `rollback_summary` | text | |
| `revision` | integer | Increments on any plan or step change |
| `created_at` | timestamp | |

Invariant: every plan has at least one step. A plan revision invalidates
approvals for changed steps.

### 3.11 PlanStep

One proposed action in a plan.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `plan_id` | UUID | |
| `order` | integer | Unique within plan |
| `action_type` | enum | `restart_service`, `rotate_secret`, `failover`, `scale`, `clear_queue`, `probe` |
| `target` | string | Synthetic service or sandbox identifier |
| `preconditions` | JSON | |
| `expected_result` | string | |
| `risk` | enum | `low`, `medium`, `high`, `critical` |
| `rollback` | string | How to undo |
| `requires_approval` | boolean | True for state-changing steps |

### 3.12 Approval

A human decision authorizing exactly one step revision.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `plan_step_id` | UUID | |
| `plan_revision` | integer | Approval is valid only for this revision |
| `actor` | string | Synthetic or local demo identity |
| `decision` | enum | `approved`, `rejected` |
| `reason` | text | Required for rejection |
| `decided_at` | timestamp | |
| `proposal_hash` | string | Hash of the approved proposal |

Invariant: one approval does not authorize another step, target or revision.

### 3.13 Execution

The result of running an approved step in a sandbox.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `plan_step_id` | UUID | |
| `approval_id` | UUID | Must reference an `approved` decision |
| `idempotency_key` | string | Unique per step attempt |
| `status` | enum | `queued`, `running`, `succeeded`, `failed`, `timed_out`, `cancelled` |
| `started_at`, `ended_at` | timestamp | |
| `sandbox_ref` | string | Provider-neutral sandbox identifier |
| `observed_result` | JSON | Redacted output |
| `error_code` | string? | Stable code, no vendor text |

### 3.14 ValidationResult

Post-execution checks.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `execution_id` | UUID | |
| `check_name` | string | |
| `expected` | string | |
| `observed` | string? | Null means inconclusive |
| `status` | enum | `passed`, `failed`, `inconclusive` |
| `side_effects` | JSON | Additional observations |
| `created_at` | timestamp | |

### 3.15 VerificationReport

Independent closure review.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `investigation_id` | UUID | |
| `verdict` | enum | `verified`, `not_verified`, `inconclusive` |
| `rationale` | text | |
| `missing_evidence` | JSON | |
| `unresolved_risks` | JSON | |
| `closure_recommendation` | enum | `close`, `keep_open`, `reopen` |
| `created_at` | timestamp | |

### 3.16 AuditEvent

Append-only record of significant actions.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | |
| `occurred_at` | timestamp | |
| `actor_type` | enum | `operator`, `agent`, `system` |
| `actor_id` | string | |
| `action` | string | Stable verb, for example `investigation.started` |
| `entity_type`, `entity_id` | string | Target |
| `correlation_id` | string | |
| `details` | JSON | Redacted, no secrets or raw prompts |

Audit events are never updated or deleted by application code.

## 4. State machines

### 4.1 Incident

```text
open --> investigating --> mitigated --> resolved
  |            |                |
  +------------+----------------+--> reopened
  |
  +--> cancelled
```

- `resolved` requires a verification verdict of `verified` and a human closure.
- `reopened` keeps the original incident id and starts a new investigation.

### 4.2 Investigation

```text
received -> triaging -> diagnosed -> planned -> awaiting_approval
                                                    |
                              +---------------------+---------------------+
                              v                                           v
                          approved                                    rejected
                              |                                           |
                              v                                           v
                          executing -> validating -> verifying -> resolved
                              |            |             |
                              +------------+-------------+-> needs_attention
                              |
                              +-> failed -> needs_attention
```

Only the domain may apply a transition. Invalid transitions produce a conflict
error and are audited.

### 4.3 Execution

```text
queued -> running -> succeeded
              |
              +-> failed
              +-> timed_out
              +-> cancelled
```

Terminal states are immutable. A retry creates a new execution with a new
idempotency key.

## 5. Invariants

1. An execution requires an approval for the same step and plan revision.
2. A rejected action cannot be executed.
3. A plan revision change invalidates previous approvals.
4. A supported hypothesis references supporting evidence.
5. A verified investigation has a complete audit trail.
6. A resolved incident has a verification report.
7. Evidence and audit records are immutable.
8. No record may contain a secret, raw credential or real patient identifier.
9. A sandbox reference points to a disposable environment, never to a host.
10. Every state-changing record links to an actor and a correlation id.

## 6. Persistence and indexing

- SQLAlchemy models live in `backend/app/infrastructure/database/models.py`; domain
  entities remain framework-free.
- The API validates `CAREOPS_DATABASE_URL` as SQLite at startup. Request handlers
  open short-lived read-only sessions, but the API never applies migrations or
  seeds data; schema creation and seeding remain explicit via `careops-db`.
- Migrations are ordered `NNNN_*.sql` files applied inside a transaction and
  recorded in `schema_migrations`. The pysqlite driver's implicit transaction
  handling is disabled so DDL is atomic and a failed migration rolls back.
- Foreign keys are enforced on every connection (`PRAGMA foreign_keys = ON`),
  with `busy_timeout = 5000`; file-backed databases use WAL journaling.
- Timestamps are stored as UTC and rehydrated as timezone-aware values by the
  `UtcDateTime` type.
- The synthetic catalog uses deterministic UUIDv5 identifiers, so reseeding is
  idempotent and stable across runs.
- JSON columns for future evidence and report tables use a schema version field to
  support evolution.
- Planned indexes: `incident(status, detected_at)`, `investigation(incident_id,
  status)`, `evidence(investigation_id, observed_at)`, `audit_event(entity_type,
  entity_id, occurred_at)`, unique `execution(idempotency_key)`. The implemented
  catalog, workflow and incident tables already carry their lookup indexes.
- Pagination uses opaque keyset cursors. Services and workflows sort by
  `(name, id)` ascending; incidents sort by `(detected_at DESC, id ASC)`. The
  read use cases currently apply the keyset predicate in memory over ordered
  repository results; a future phase will push it into SQL with covering indexes.

## 7. Synthetic data and retention

- Seed data is versioned and deterministic.
- Demo reset drops and reseeds only the synthetic dataset.
- Evidence payloads are redacted at write time, not at read time.
- Agent traces and prompts are retained for the investigation only if explicitly
  enabled; default retention is metadata and redacted summaries.
- Local artifacts live outside Git and outside container images.
