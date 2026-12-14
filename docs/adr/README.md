# Architecture Decision Records

CareOps AI — AWS Hackathon Edition. Each record captures one decision, its
context and its consequences. Status values: Proposed, Accepted, Superseded.

| ADR | Title | Status |
| --- | --- | --- |
| [0001](0001-modular-monolith.md) | Modular monolith for Phase 01 | Accepted |
| [0002](0002-clean-architecture.md) | Clean Architecture with dependencies pointing inward | Accepted |
| [0003](0003-gemini-temporary-provider.md) | Gemini as a temporary provider while Bedrock is blocked | Accepted (temporary) |
| [0004](0004-interchangeable-ai-providers.md) | Interchangeable AI providers behind an application port | Accepted |
| [0005](0005-docker-compose-mvp.md) | Docker Compose for the local MVP | Accepted |
| [0006](0006-aws-target-infrastructure.md) | AWS as the target infrastructure (not created in Phase 01) | Accepted (target) |
| [0007](0007-sqlite-read-model.md) | SQLite read model for the Phase 02 synthetic incident core | Accepted |

## Related documents

- `docs/architecture/agent-catalog.md` — the six agents and their authority
  boundaries.
- Root `README.md` — run instructions, quality gates and current limitations.
