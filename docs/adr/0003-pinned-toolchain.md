# ADR-0003: Exact-pinned toolchain and reproducible environments

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [README](../../README.md), [Requirements](../requirements/requirements.md)

## Context

The demo must behave the same on the developer machine, in CI and in the
container stack. AI SDKs move quickly, and a floating dependency can change
behavior or break compatibility between Gemini, ADK and MCP. The project also
needs a toolchain that reviewers can reproduce without guessing.

## Decision

- Pin the runtime: Python 3.12.10 and Node.js 24.22.3 with npm 11.19.1.
- Pin backend dependencies to exact versions in `backend/pyproject.toml`.
- Pin frontend dependencies to exact versions and commit `package-lock.json`.
- Use the standard library `venv` at `backend/.venv` and an editable install with
  the `dev` extra. Do not use `uv`, Poetry or Conda.
- Use `npm ci` for reproducible frontend installs.
- Require `>=3.12,<3.13` for the backend package to prevent silent minor upgrades.
- Introduce a new dependency only in the phase that needs it.
- Update pins deliberately, with a full lint, type, test and build run.

## Consequences

### Positive

- Reproducible local, CI and container behavior.
- Dependency upgrades are explicit review events.
- Compatibility constraints are visible before installation.
- Reviewers can rebuild the environment with documented commands.

### Negative / trade-offs

- Security updates require manual pin bumps.
- Some transitive dependencies may lag behind their latest releases.
- Contributors cannot rely on a resolver picking convenient versions.

### Follow-up

- Add an automated dependency update check without auto-merge.
- Record the ADK, Gemini, MCP and Sandcovery pins when those phases start.
- Consider container digest pinning in a later hardening pass.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Version ranges (`^`, `~`, `>=`) | Non-deterministic builds and surprise breakage |
| Poetry or uv | Extra tooling and lock format for a small project |
| Global Python environment | Not reproducible and risks polluting the host |
| `npm install` in CI | Can rewrite the lockfile and drift from the reviewed state |

## References

- [README](../../README.md)
- [Repository structure](../architecture/repository-structure.md)
- [Quality gates](0006-quality-gates-and-e2e.md)
