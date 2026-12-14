# ADR 0005 — Docker Compose for the local MVP

- Status: Accepted
- Date: 2026-12-13

## Context

The hackathon demo must start from a clean machine with one command, without AWS
spend or manual setup. At the same time the containers must follow basic
production hygiene: non-root users, no privileged mode, no Docker socket, no
secrets in images.

## Decision

Ship a two-service Docker Compose stack under the project name `careops-ai-aws`:

- `backend`: FastAPI on an internal port, unprivileged user `10001`, read-only
  root filesystem, `cap_drop: [ALL]`, `no-new-privileges`, `/tmp` tmpfs.
- `frontend`: nginx unprivileged image on port `8080`, read-only root with
  writable caches in tmpfs, same hardening.
- A private bridge network; only the frontend and backend ports are published,
  and only on `127.0.0.1`.
- nginx proxies `/api/*` to `backend:8000`, so the browser uses same-origin
  requests and no CORS exception is needed in the container deployment.
- Both services declare health checks; the frontend waits for the backend.
- Host ports are configurable (`BACKEND_PORT`, `FRONTEND_PORT`) and default
  outside the ports used by the pre-existing local stack.

No AWS credential, API key or `.env` file is copied into an image.

## Consequences

### Positive

- One command to demonstrate the full stack.
- Hardening defaults are visible and reviewable.
- Port and project isolation allow the new edition to run next to other stacks.

### Negative / accepted trade-offs

- Compose is not the production orchestrator; AWS deployment is a later phase.
- Bind mounts are avoided, so image rebuilds are required after code changes.
- nginx adds a proxy hop and a second image to maintain.

## Verification

See the root `README.md` for the exact commands and the recorded health checks.
