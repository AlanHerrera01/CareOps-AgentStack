# ADR-0006: Quality gates and E2E against the real stack

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Requirements](../requirements/requirements.md), [README](../../README.md)

## Context

An agent system can pass unit tests while failing in the assembled stack because
of container networking, CORS, CSP, build-time configuration or startup order.
The project needs fast feedback for developers and a trustworthy end-to-end check
for the demo path.

## Decision

- Backend: Ruff lint and format, strict Mypy, Pytest with branch coverage, and a
  95% failure threshold.
- Frontend: Prettier, ESLint, TypeScript, Vitest with coverage thresholds of 90%
  statements/lines, 80% branches and 95% functions, plus a production build.
- E2E: Playwright Chromium against the real Docker Compose stack.
- Compose lifecycle is managed by Playwright global setup and teardown;
  `E2E_KEEP_STACK=1` keeps the stack for inspection.
- CI is split into backend, frontend and E2E jobs.
- Coverage artifacts are always uploaded; Playwright traces and reports are
  uploaded on failure.
- Workflow changes are validated locally with `actionlint`.
- Generated artifacts are excluded from Git, Prettier and ESLint.
- Remote CI is not reported as green until it has actually run on GitHub.

## Consequences

### Positive

- The demo path is tested as users experience it.
- Coverage thresholds prevent silent erosion.
- Failures produce artifacts that can be diagnosed after the run.
- The pipeline mirrors local commands.

### Negative / trade-offs

- E2E is slower and depends on Docker.
- Thresholds can encourage low-value tests if not reviewed.
- Playwright against Compose needs free ports and a clean environment.
- Local validation cannot guarantee a green remote run.

### Follow-up

- Add architecture boundary tests when real packages exist.
- Add a fake-model and fake-tool integration test for agent flows.
- Consider a gated live smoke job that is not required for merges.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Mocked E2E only | Would miss CSP, CORS, build and container issues |
| Single CI job | Slower feedback and unclear failure ownership |
| Lower or no coverage thresholds | Quality erosion under time pressure |
| Snapshot tests as primary coverage | Brittle and does not prove behavior |

## References

- [Requirements](../requirements/requirements.md)
- [Architecture overview](../architecture/overview.md)
- [README](../../README.md)
