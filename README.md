# CareOps AI — AWS Hackathon Edition

Multi-agent platform for healthcare IT resilience. **Phase 02: synthetic
incident core.** Synthetic data only. No clinical diagnosis. No real patient
data.

This edition is an independent rebuild started from a clean worktree. It does not
modify or depend on the earlier `CareOps-AgentStack` implementation.

---

## What Phase 02 delivers

- A synthetic incident domain: services, incidents and ordered evidence with
  explicit validation rules.
- A SQLite read model seeded deterministically at startup. No AWS service, no
  paid database and no new runtime dependency.
- Read-only endpoints for the service catalog, incident list and incident detail,
  with severity/status/search filters and limit/offset pagination.
- Bilingual (Spanish / English) service, incident list and incident detail
  screens with loading, empty, not-found and error states.
- The Phase 01 foundation retained: FastAPI backend, strict TypeScript UI,
  provider-independent AI contract, six-agent catalog, hardened Compose stack,
  quality gates and CI workflow.

### Explicitly out of scope for Phase 02

- Real LLM calls, automatic provider fallback, prompt or tool execution.
- Agent runtime, sandbox execution, incident write operations and audit storage.
- AWS resources of any kind, IAM, Bedrock access, paid services.
- Authentication, authorization and real incident or patient data.
- Recovery actions, approvals or verification workflows.

---

## Stack

| Tier | Technology |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, Pydantic Settings, Uvicorn, stdlib `sqlite3` |
| Frontend | React 19, TypeScript (strict), Vite 8, Tailwind CSS 4, shadcn/ui, React Router, TanStack Query, i18next, Lucide |
| Quality | Pytest, Ruff, Mypy (strict), ESLint, Prettier, Vitest |
| Delivery | Docker, Docker Compose, nginx (unprivileged), GitHub Actions |

React Flow and Recharts are installed for later phases and are not used yet.

---

## Repository layout

```text
.
├── backend/
│   ├── app/
│   │   ├── domain/           # agents, incidents, rules (stdlib only)
│   │   ├── application/      # ports, errors, use cases
│   │   ├── infrastructure/   # LLM adapters, SQLite read model, factory
│   │   ├── presentation/     # FastAPI routes, schemas, middleware
│   │   ├── core/             # settings, JSON logging
│   │   └── main.py           # app factory
│   ├── tests/
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── app/              # root, router, layout
│   │   ├── components/       # header, badges, feedback states, ui
│   │   ├── hooks/            # health, services, incidents queries
│   │   ├── locales/{en,es}/
│   │   ├── pages/            # landing, services, incidents, detail
│   │   ├── services/         # HTTP client, strict parsers, contracts
│   │   ├── types/            # camelCase frontend models
│   │   └── lib/
│   ├── nginx.conf
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── adr/                  # seven architecture decision records
│   └── architecture/
├── .github/workflows/ci.yml
├── docker-compose.yml
└── .env.example
```

---

## Quick start with Docker

Requires Docker Engine or Docker Desktop with Compose v2.

```bash
cp .env.example .env        # optional; defaults are safe and fictional
docker compose -p careops-ai-aws up --build -d
```

Default published ports (loopback only):

| Service | URL |
| --- | --- |
| Frontend | http://127.0.0.1:8080 |
| Services | http://127.0.0.1:8080/services |
| Incidents | http://127.0.0.1:8080/incidents |
| Backend health | http://127.0.0.1:8000/api/v1/health |
| API docs | http://127.0.0.1:8000/docs |

To run next to another stack, override the host ports:

```bash
BACKEND_PORT=8010 FRONTEND_PORT=8090 docker compose -p careops-ai-aws up --build -d
```

PowerShell:

```powershell
$env:BACKEND_PORT = "8010"
$env:FRONTEND_PORT = "8090"
docker compose -p careops-ai-aws up --build -d
```

Verify:

```bash
curl http://127.0.0.1:8000/api/v1/health
curl http://127.0.0.1:8080/api/v1/health         # same-origin proxy through nginx
curl http://127.0.0.1:8000/api/v1/services
curl "http://127.0.0.1:8000/api/v1/incidents?severity=critical&limit=6&offset=0"
curl http://127.0.0.1:8000/api/v1/incidents/inc-2026-0001
```

Expected backend payload:

```json
{"status":"healthy","service":"careops-api","version":"0.1.0"}
```

The seed contains **8 services** and **4 incidents** (`INC-2026-0001` …
`INC-2026-0004`) with evidence counts `6, 3, 3, 2`. The dataset is rebuilt when
`SEED_VERSION` changes and is ephemeral in Compose by design.

Stop:

```bash
docker compose -p careops-ai-aws down
```

The project name is `careops-ai-aws` on purpose, so this stack does not replace
the pre-existing local stack that may already use ports 8000 and 8080.

> **Secret hygiene:** if your shell exports `GEMINI_API_KEY`, Compose forwards it
> into the backend container. No phase calls a real model yet. For a shareable
> demo, run with `GEMINI_API_KEY=` (empty) as shown in the verification log below.

### Corporate TLS inspection

If image builds fail while downloading packages with a certificate error (some
antivirus products and corporate proxies intercept TLS), pass the root CA as a
PEM build argument. It is empty by default and only used at build time.

```powershell
$env:EXTRA_CA_PEM = Get-Content -Raw C:\certs\corporate-root.pem
docker compose -p careops-ai-aws build
```

```bash
EXTRA_CA_PEM="$(cat /path/to/corporate-root.pem)" docker compose -p careops-ai-aws build
```

Never commit the CA file or any credential.

---

## Local development

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

On startup the backend creates and seeds `data/careops.db` (relative to the
backend working directory). Delete the file or change `DATABASE_PATH` to force a
fresh seed. `:memory:` is rejected on purpose.

### Frontend

```bash
cd frontend
npm ci
cp .env.example .env.local     # VITE_API_BASE_URL points at the backend
npm run dev                    # http://localhost:5173
```

In the browser, `VITE_API_BASE_URL` selects the backend origin. In the Docker
image it is built empty so the SPA calls `/api` on its own origin and nginx
proxies to the backend container.

---

## Health contract

`GET /api/v1/health` returns exactly:

```json
{"status":"healthy","service":"careops-api","version":"0.1.0"}
```

The endpoint reports **the backend process only**. It does not check Gemini,
Bedrock, AWS, DynamoDB, S3 or any other external system, and it never reports an
unconnected dependency as healthy. The frontend validates that contract and shows
an explicit error if the payload does not match.

Every response carries an `X-Request-ID` header (validated or generated) that is
also included in structured JSON logs.

---

## Synthetic incident API (Phase 02)

All endpoints are read-only, versioned under `/api/v1` and return synthetic data
only.

| Method | Path | Behavior |
| --- | --- | --- |
| `GET` | `/services` | Full catalog ordered by `tier, name`; includes `items` and `total` |
| `GET` | `/services/{service_id}` | One service or the stable `not_found` envelope |
| `GET` | `/incidents` | Filtered page ordered by `started_at DESC, id ASC` |
| `GET` | `/incidents/{incident_id}` | Incident detail with affected services and ordered evidence |

Incident list query parameters:

| Parameter | Rules |
| --- | --- |
| `severity` | `critical`, `high`, `medium`, `low` |
| `status` | `open`, `investigating`, `mitigated`, `resolved` |
| `search` | Case-insensitive, max 80 characters, matches code/title/summary |
| `limit` | 1–100, default 20 |
| `offset` | ≥ 0, default 0 |

The list response is `{items, total, limit, offset}` and each item includes
`evidence_count`. The detail response adds `affected_services` and the
oldest-first `evidence` timeline. The frontend normalizes the API's snake_case
keys to camelCase, validates every payload and rejects contract drift with
`invalid_response` instead of rendering partial data.

---

## Configuration

Values are read from environment variables and an optional `.env`. Secrets are
never committed or baked into images.

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_NAME` | `CareOps AI` | Display name |
| `APP_VERSION` | `0.1.0` | Version reported by health |
| `APP_ENV` | `development` | `development`, `test` or `production` |
| `APP_DEBUG` | `false` | Debug flag |
| `SERVICE_NAME` | `careops-api` | Service identifier in health and logs |
| `API_V1_PREFIX` | `/api/v1` | API version prefix |
| `CORS_ORIGINS` | localhost:5173 | JSON list of allowed origins; wildcards rejected |
| `LOG_LEVEL` | `INFO` | Structured log level |
| `DATABASE_PATH` | `data/careops.db` | SQLite read model; `:memory:` and non-database suffixes rejected |
| `LLM_PROVIDER` | `gemini` | `gemini`, `bedrock` or `fake` |
| `GEMINI_API_KEY` | empty | Required only when Gemini generation is implemented |
| `GEMINI_MODEL` | empty | Gemini model identifier |
| `AWS_REGION` | `us-east-1` | Target AWS region |
| `BEDROCK_MODEL_ID` | `us.amazon.nova-2-lite-v1:0` | Target Bedrock model |

`.env.example` contains fictional values and is safe to publish.

---

## Architecture

Clean Architecture with dependencies pointing inward:

```text
presentation  ->  application  ->  domain
                        ^
                        |
                 infrastructure
```

- **Domain** — agents, incidents, evidence invariants, authority boundaries and
  rules. Standard library only.
- **Application** — ports (`LLMProvider`, `ServiceCatalogRepository`,
  `IncidentRepository`), use cases and application errors.
- **Infrastructure** — adapters that translate vendor SDKs or SQLite into ports.
- **Presentation** — FastAPI routes, schemas and HTTP middleware.

`backend/tests/test_architecture.py` fails the build if an inner layer imports a
framework, a vendor SDK or an outward layer.

### AI provider strategy

`LLMProvider` is a framework-free async port. Adapters:

| Adapter | Current behavior (Phase 02) |
| --- | --- |
| `FakeLLMProvider` | deterministic scripted responses, offline tests |
| `GeminiLLMProvider` | validates config; refuses generation, no network call |
| `BedrockLLMProvider` | validates config; refuses generation, no network call |

`build_llm_provider(settings)` is the only configuration-to-adapter mapping.
Bedrock is blocked at the account level (access error 002), so Gemini is the
temporary provider for later phases. Adding Bedrock later means implementing one
adapter; business logic does not change. See ADR 0003 and ADR 0004.

### Synthetic read model

`SqliteDatabase` implements the catalog and incident repository ports with the
Python standard library. Startup seeds the deterministic dataset described by
`SEED_VERSION`, and the Compose backend writes to `/tmp/careops.db` inside a
read-only container with a `tmpfs` mount. Because the data is synthetic and
read-only, restarting the stack reseeds it. See ADR 0007.

### Agent catalog

AG01 Orchestrator, AG02 Diagnostic, AG03 Human Impact, AG04 Recovery,
AG05 Validation, AG06 Verification. No agent may execute a repair or approve its
own action. Details: `docs/architecture/agent-catalog.md`.

---

## Quality gates

Run everything locally:

```bash
# Backend
cd backend
python -m ruff check app tests
python -m ruff format --check app tests
python -m mypy app tests
python -m pytest --cov=app --cov-report=term-missing

# Frontend
cd frontend
npm run lint
npm run typecheck
npm run format:check
npm run test:coverage
npm run build
```

CI (`.github/workflows/ci.yml`) runs the same commands on every push and pull
request. The workflow is committed but remote execution is not claimed here.

### Recorded local results (2026-12-13, Phase 02)

| Gate | Result |
| --- | --- |
| Ruff lint | Passed |
| Ruff format check | Passed |
| Mypy strict | Passed, 57 files |
| Pytest | 111 passed |
| Backend coverage | 98.61% |
| ESLint | Passed |
| TypeScript strict | Passed |
| Prettier check | Passed |
| Vitest | 99 passed |
| Frontend coverage | 99.39% statements, 95.04% branches, 100% functions |
| Vite production build | Passed |

Docker verification is recorded in the run log below.

---

## Security and data handling

- Synthetic data only. Do not add real patient information.
- The SQLite read model contains fabricated services, incidents and evidence. In
  Compose it lives on an ephemeral `tmpfs` inside a read-only container.
- No secrets in source, `.env.example`, images or logs.
- Structured JSON logging redacts sensitive keys (`api_key`, `authorization`,
  `password`, `secret`, `token`, `cookie`).
- CORS denies wildcard origins and only allows configured origins.
- Error responses use a stable envelope and do not leak stack traces or input
  values.
- Containers run as non-root, read-only, without added capabilities and with
  `no-new-privileges`.
- No Docker socket is mounted; no privileged containers.
- Only loopback ports are published by default.

---

## Limitations

- No authentication or multi-tenancy.
- The incident core is read-only: no create, update or audit trail.
- SQLite is a local read model, not a production database; Compose data is
  ephemeral and reseeded on restart.
- No real AI provider calls or agent execution.
- Health covers the API process only.
- AWS topology is documented, not deployed.
- Frontend uses React Flow and Recharts dependencies that are not yet rendered.
- Compose is for local demo, not production orchestration.

---

## Phase 03 readiness

The following are ready for the next phase:

- domain invariants and read-model ports that a managed store can implement;
- deterministic seed data that API and UI tests can assert on;
- versioned endpoints with filtering and pagination already validated end to end;
- provider port and factory, so Bedrock can replace Gemini without touching rules;
- agent catalog and authority boundaries, already covered by tests;
- versioned API prefix, error envelope and request correlation;
- same-origin nginx proxy, so browser calls stay simple;
- container images that map to ECS Fargate and S3 + CloudFront;
- CI commands that match the local gates.

Phase 03 must start only after approval. This repository intentionally stops at
the Phase 02 synthetic incident core.

---

## Documentation

- `docs/adr/README.md` — index of the seven ADRs.
- `docs/adr/0007-sqlite-read-model.md` — Phase 02 storage decision.
- `docs/architecture/agent-catalog.md` — agents and separation of duties.
- `LICENSE` — project license.

---

## Run log (Docker)

Verification run on 2026-12-13 (Phase 02), Windows + Docker Desktop, project
`careops-ai-aws`, host ports 8010 (backend) and 8090 (frontend). The
pre-existing local stack on 8000/8080 was left running and untouched.

| Check | Result |
| --- | --- |
| `docker compose build` | Backend and frontend images rebuilt |
| Backend image | `careops-ai-backend:0.1.0`, 264 MB |
| Frontend image | `careops-ai-frontend:0.1.0`, 82.7 MB |
| Backend container | `healthy`, uid 10001, read-only, cap drop ALL, no-new-privileges |
| Frontend container | `healthy`, uid 101, nginx unprivileged, read-only, cap drop ALL |
| Mounts | Only `tmpfs /tmp` on the backend; no Docker socket, no host binds |
| Ports | `127.0.0.1:8010->8000/tcp`, `127.0.0.1:8090->8080/tcp` |
| `GET /api/v1/health` (direct) | 200 `{"status":"healthy","service":"careops-api","version":"0.1.0"}` |
| `GET /api/v1/health` (nginx proxy) | 200, identical payload |
| `GET /api/v1/services` | 200, `total=8`, ordered by `tier, name` |
| `GET /api/v1/services/svc-integration-gateway` | 200, `Integration Gateway` |
| `GET /api/v1/incidents?limit=6&offset=0` | 200, `total=4`, codes `INC-2026-0001` … `0004` |
| `GET /api/v1/incidents?severity=critical` | 200, `total=1` |
| `GET /api/v1/incidents?search=gateway` | 200, `total=1` |
| `GET /api/v1/incidents/inc-2026-0001` | 200, 3 affected services, 6 evidence items, `evidence_count=6` |
| Unknown incident | 404 `not_found` envelope with `request_id`, no stack trace |
| Invalid `severity` | 422 `validation_error` envelope with a field detail |
| Seeded SQLite file | `/tmp/careops.db` present inside the backend container |
| `GET /healthz` (frontend) | 200 `ok` |
| Frontend SPA `/services` | 200, `CareOps AI` title |
| CORS allowed origin | `http://localhost:8090` reflected |
| CORS denied origin | Rejected with 400 |
| `GEMINI_API_KEY` in container | Empty |

Build note: this host's antivirus intercepts TLS, so package downloads inside
the build needed the optional `EXTRA_CA_PEM` build argument. With a normal
network the argument stays empty and the public CA bundle is used. The CA was
passed only for this local build and is not stored in the repository.

To stop this verification stack:

```bash
docker compose -p careops-ai-aws down
```
