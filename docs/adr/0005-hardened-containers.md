# ADR-0005: Hardened, non-root, read-only containers

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Threat model](../security/threat-model.md), [README](../../README.md)

## Context

The demo runs containers on a developer laptop and in CI. A vulnerable service or
a misconfigured sandbox must not become host access. The backend will eventually
coordinate sandbox execution, which makes container isolation a first-order
concern rather than an afterthought.

## Decision

- Use multi-stage builds with pinned base images:
  `python:3.12.10-slim-bookworm`, `node:24.22.3-alpine` and
  `nginxinc/nginx-unprivileged:1.29.8-alpine`.
- Run the backend as a dedicated non-root user (UID 10001).
- Run the frontend as the nginx unprivileged user (UID 101).
- Use a read-only root filesystem with bounded `tmpfs` mounts.
- Drop all Linux capabilities and set `no-new-privileges:true`.
- Publish ports on `127.0.0.1` only.
- Do not mount the Docker socket, run privileged or pass secrets in images.
- Exclude `.env` files from build contexts.
- Add healthchecks for both services.
- Bake the API URL at frontend build time and keep the nginx CSP `connect-src` in
  sync.
- Serve security headers and immutable asset caching from nginx.

## Consequences

### Positive

- A compromised process has limited ability to modify the container or host.
- The Compose stack mirrors the security posture expected in review.
- The sandbox fallback cannot accidentally inherit Docker control.
- Build contexts cannot leak local environment files.

### Negative / trade-offs

- Read-only images complicate debugging and require explicit writable paths.
- Rebuilding is required when the API URL changes.
- The unprivileged nginx image uses a non-standard port and user.
- Digest pinning is still pending.

### Follow-up

- Pin base images by digest in a later hardening pass.
- Add image scanning to CI when the pipeline stabilizes.
- Keep the sandbox worker separate from the API container.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Run as root for convenience | Unacceptable escalation surface |
| Mount the Docker socket for sandboxing | Host compromise risk |
| Writable root filesystem | Persistence and tampering risk |
| `network_mode: host` | Breaks isolation and port control |
| Unpinned `latest` images | Non-reproducible and unpredictable |

## References

- [Threat model](../security/threat-model.md)
- [Sandbox strategy](0010-sandbox-strategy.md)
- [README](../../README.md)
