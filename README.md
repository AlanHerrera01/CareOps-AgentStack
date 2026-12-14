# CareOps AI — AWS Hackathon Edition

Multi-agent platform for healthcare IT resilience. **Phase 01: technical
foundation.** Synthetic data only. No clinical diagnosis. No real patient data.

This edition is an independent rebuild started from a clean worktree. It does not
modify or depend on the earlier `CareOps-AgentStack` implementation.

---

## What Phase 01 delivers

- A FastAPI backend with a stable health contract and clean layered architecture.
- A bilingual (Spanish / English) React + TypeScript interface with explicit
  loading and error states and a live backend connection card.
- A provider-independent AI contract with `fake`, `gemini` and `bedrock`
  adapters. **No real model calls are made in Phase 01.**
- The six-agent catalog (AG01–AG06) with authority denied by default.
- Hardened Docker Compose stack for local demonstration.
- Automated quality gates for backend and frontend, plus a GitHub Actions
  workflow.
- Six ADRs documenting the key decisions.

### Explicitly out of scope for Phase 01

- Real LLM calls, automatic provider fallback, prompt or tool execution.
- Agent runtime, sandbox execution, persistence or audit storage.
- AWS resources of any kind, IAM, Bedrock access, paid services.
- Authentication, authorization and real incident data.
- Phase 02 features.

---

## Stack

| Tier | Technology |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, Pydantic Settings, Uvicorn |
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
│   │   ├── domain/           # agents, rules (stdlib only)
│   │   ├── application/      # ports, errors, use cases
│   │   ├── infrastructure/   # LLM adapters, factory
│   │   ├── presentation/     # FastAPI routes, schemas, middleware
│   │   ├── core/             # settings, JSON logging
│   │   └── main.py           # app factory
│   ├── tests/
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── app/              # root, router, layout
│   │   ├── components/       # header, status card, language selector, ui
│   │   ├── hooks/
│   │   ├── locales/{en,es}/
│   │   ├── pages/
│   │   ├── services/         # HTTP client and health contract
│   │   └── lib/
│   ├── nginx.conf
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── adr/                  # six architecture decision records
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
curl http://127.0.0.1:8080/api/v1/health   # same-origin proxy through nginx
```

Expected backend payload:

```json
{"status":"healthy","service":"careops-api","version":"0.1.0"}
```

Stop:

```bash
docker compose -p careops-ai-aws down
```

The project name is `careops-ai-aws` on purpose, so this stack does not replace
the pre-existing local stack that may already use ports 8000 and 8080.

> **Secret hygiene:** if your shell exports `GEMINI_API_KEY`, Compose forwards it
> into the backend container. Phase 01 never uses it. For a shareable demo, run
> with `GEMINI_API_KEY=` (empty) as shown in the verification log below.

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

- **Domain** — agents, authority boundaries and rules. Standard library only.
- **Application** — ports (including `LLMProvider`) and application errors.
- **Infrastructure** — adapters that translate vendor SDKs to ports.
- **Presentation** — FastAPI routes, schemas and HTTP middleware.

`backend/tests/test_architecture.py` fails the build if an inner layer imports a
framework, a vendor SDK or an outward layer.

### AI provider strategy

`LLMProvider` is a framework-free async port. Adapters:

| Adapter | Phase 01 behavior |
| --- | --- |
| `FakeLLMProvider` | deterministic scripted responses, offline tests |
| `GeminiLLMProvider` | validates config; refuses generation, no network call |
| `BedrockLLMProvider` | validates config; refuses generation, no network call |

`build_llm_provider(settings)` is the only configuration-to-adapter mapping.
Bedrock is blocked at the account level (access error 002), so Gemini is the
temporary provider for later phases. Adding Bedrock later means implementing one
adapter; business logic does not change. See ADR 0003 and ADR 0004.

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

### Recorded local results (2026-12-13)

| Gate | Result |
| --- | --- |
| Ruff lint | Passed |
| Ruff format check | Passed |
| Mypy strict | Passed, 38 source files |
| Pytest | 47 passed |
| Backend coverage | 97.93% |
| ESLint | Passed |
| TypeScript strict | Passed |
| Prettier check | Passed |
| Vitest | 42 passed |
| Frontend coverage | 98.33% statements, 91.66% branches |
| Vite production build | Passed |

Docker verification is recorded in the run log below.

---

## Security and data handling

- Synthetic data only. Do not add real patient information.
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
- No database, no persistence, no audit trail.
- No real AI provider calls or agent execution.
- Health covers the API process only.
- AWS topology is documented, not deployed.
- Frontend uses React Flow and Recharts dependencies that are not yet rendered.
- Compose is for local demo, not production orchestration.

---

## Phase 02 readiness

The following are ready for the next phase:

- provider port and factory, so Bedrock can replace Gemini without touching rules;
- agent catalog and authority boundaries, already covered by tests;
- versioned API prefix, error envelope and request correlation;
- same-origin nginx proxy, so browser calls stay simple;
- container images that map to ECS Fargate and S3 + CloudFront;
- CI commands that match the local gates.

Phase 02 must start only after approval. This repository intentionally stops at
the Phase 01 foundation.

---

## Documentation

- `docs/adr/README.md` — index of the six ADRs.
- `docs/architecture/agent-catalog.md` — agents and separation of duties.
- `LICENSE` — project license.

---

## Run log (Docker)

Verification run on 2026-12-13, Windows + Docker Desktop, project
`careops-ai-aws`, host ports 8010 (backend) and 8090 (frontend). The
pre-existing local stack on 8000/8080 was left running and untouched.

| Check | Result |
| --- | --- |
| `docker compose build` | Backend and frontend images built |
| Backend image | `careops-ai-backend:0.1.0`, 264 MB |
| Frontend image | `careops-ai-frontend:0.1.0`, 82.7 MB |
| Backend container | `healthy`, uid 10001, read-only, cap drop ALL, no-new-privileges |
| Frontend container | `healthy`, uid 101, nginx unprivileged, read-only, cap drop ALL |
| Mounts | None (no Docker socket, no host binds) |
| Ports | `127.0.0.1:8010->8000/tcp`, `127.0.0.1:8090->8080/tcp` |
| `GET /api/v1/health` (direct) | 200 `{"status":"healthy","service":"careops-api","version":"0.1.0"}` |
| `GET /api/v1/health` (nginx proxy) | 200, identical payload |
| `GET /healthz` (frontend) | 200 `ok` |
| Frontend SPA + JS asset | 200, `CareOps AI` title |
| CORS allowed origin | `http://localhost:8090` reflected |
| CORS denied origin | Rejected with 400 |
| Unknown route | 404 envelope with `request_id`, no stack trace |
| `GEMINI_API_KEY` in container | Empty |
| `/docs` | 200 |

Build note: this host's antivirus intercepts TLS, so package downloads inside
the build needed the optional `EXTRA_CA_PEM` build argument. With a normal
network the argument stays empty and the public CA bundle is used. The CA was
passed only for this local build and is not stored in the repository.

To stop this verification stack:

```bash
docker compose -p careops-ai-aws down
```
