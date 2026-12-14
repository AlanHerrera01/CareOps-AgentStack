# CareOps AI · Repositorio de la Hackathon AWS desde Cero 2026

[Documentación](../README.md) · [Guía de desarrollo](../development.md) · [Arquitectura AWS](aws.md)

| Ubicación | Función en la entrega |
| --- | --- |
| [Material para el jurado](../hackathon/submission.md) | Presentación, capítulos y recorrido de evaluación |
| [Configuración de EC2](../../compose.aws.yaml) | Modo de lectura y envío de registros a CloudWatch |
| [Docker Compose](../../docker-compose.yml) | Inicia Nginx y FastAPI |
| [Aplicación](../../frontend/src/features/) | Interfaz de incidentes, investigación y aprobaciones |
| [Conexión con la API](../../frontend/public/conexion.js) | Consultas reales del catálogo local |
| [Backend](../../backend/app/) | Servicios de lectura y persistencia SQLite |

El árbol de referencia que sigue incluye directorios previstos para futuras fases. La propuesta para AWS se documenta en la guía de arquitectura.

## Target tree

```text
careops-ai/
├── backend/                          # Phase 01.3
│   ├── app/
│   │   ├── domain/                   # Entities, value objects, policies, exceptions
│   │   │   ├── catalog/              # Phase 01.9: services, dependencies, workflows
│   │   │   ├── incidents/            # Phase 01.9: incidents and affected services
│   │   │   └── shared/               # Phase 01.9: time and text invariants
│   │   ├── application/              # Use cases, ports and application services
│   │   │   ├── ports/                # Phase 01.9: repository protocols
│   │   │   ├── use_cases/            # Phase 01.10: catalog and incident reads
│   │   │   ├── pagination.py         # Phase 01.10: opaque keyset cursors
│   │   │   └── services/
│   │   ├── agents/                   # Reserved for the multi-agent layer (future phase)
│   │   ├── infrastructure/           # Adapters for external technology
│   │   │   ├── catalog/              # Phase 01.9: deterministic synthetic seed
│   │   │   ├── database/             # Phase 01.9: engine, sessions, ORM and SQL migrations
│   │   │   │   └── migrations/       # Ordered `NNNN_*.sql` schema versions
│   │   │   ├── repositories/         # Phase 01.9: SQLAlchemy repository adapters
│   │   │   ├── llm/
│   │   │   ├── sandbox/
│   │   │   ├── mcp/
│   │   │   └── security/
│   │   ├── presentation/             # REST API, schemas and middleware
│   │   │   ├── api/                  # Phase 01.10: catalog and incident routers
│   │   │   ├── schemas/              # Phase 01.10: public response contracts
│   │   │   ├── mappers.py            # Phase 01.10: domain-to-response mapping
│   │   │   └── middleware/
│   │   ├── core/                     # Settings, logging and error handling
│   │   ├── composition.py            # Phase 01.10: HTTP composition root
│   │   └── main.py                   # Application entry point
│   ├── tests/                        # Phase 01.6–01.10: unit, contract and schema tests
│   ├── Dockerfile                    # Multi-stage runtime image
│   ├── .dockerignore
│   └── pyproject.toml
├── frontend/                         # Phase 01.4
│   ├── src/
│   │   ├── app/                      # Application shell and routing
│   │   ├── features/                 # Feature modules
│   │   ├── components/               # Shared and shadcn/ui components
│   │   ├── hooks/
│   │   ├── services/                 # HTTP clients and backend contracts
│   │   ├── types/
│   │   ├── locales/
│   │   │   ├── en/
│   │   │   └── es/
│   │   ├── lib/
│   │   └── test/                     # Vitest setup (test files are colocated)
│   ├── e2e/                          # Playwright end-to-end tests and Compose lifecycle
│   ├── Dockerfile                    # Multi-stage static build
│   ├── nginx.conf                    # Unprivileged server, CSP and SPA fallback
│   ├── playwright.config.ts
│   ├── .dockerignore
│   └── package.json
├── mcp-server/                       # Future phase: MCP tool server
├── medical-center-simulator/         # Future phase: executable simulated services
├── infrastructure/
│   └── sandbox/                      # Future phase: Sandcovery and Docker sandbox definitions
├── docs/
│   ├── requirements/                 # Phase 01.8: scope, requirements and constraints
│   │   └── requirements.md
│   ├── architecture/                 # Phase 01.7–01.8: research and architecture
│   │   ├── overview.md
│   │   ├── agent-architecture.md
│   │   ├── data-model.md
│   │   ├── external-integrations.md  # Phase 01.7: Gemini, ADK, MCP and Sandcovery
│   │   └── repository-structure.md   # Phase 01.2: target layout and boundaries
│   ├── adr/                          # Phase 01.8–01.10: 14 accepted ADRs
│   │   ├── README.md
│   │   └── 0001-...-0014-*.md
│   ├── api/                          # Phase 01.8: API contracts
│   │   └── api-contract.md
│   ├── security/                     # Phase 01.8: threat model and controls
│   │   └── threat-model.md
│   └── hackathon/                    # Phase 01.8: judging and demo material
│       └── recorrido.md
├── scripts/                          # Reproducible development and quality scripts
├── .github/
│   └── workflows/
│       └── ci.yml                    # Phase 01.6: quality gates, coverage and E2E
├── .env.example                      # Phase 01.3 and 01.9: fictitious configuration values
├── .gitignore
├── .dockerignore
├── .editorconfig
├── docker-compose.yml                # Phase 01.5: local two-service stack
└── README.md
```

## Layer responsibilities

| Layer | Owns | May depend on |
| --- | --- | --- |
| Domain | Entities, value objects, invariants, domain policies and exceptions | Nothing outside the standard library |
| Application | Use cases, ports, application services and workflow coordination | Domain |
| Infrastructure | Database, repositories, LLM, MCP, sandbox and security adapters | Application, Domain |
| Presentation | REST controllers, schemas, middleware and exposure concerns | Application, Domain |
| Composition root | Request-scoped wiring between HTTP dependencies and adapters | Application, Infrastructure |

`agents/` is a separate boundary for the planned multi-agent system. Agent code
will consume application ports and scoped tools; it will not bypass the domain
or infrastructure contracts.

## Dependency rules

1. Dependencies always point inward: Presentation/Infrastructure → Application →
   Domain.
2. Domain imports no framework, ORM, HTTP client or AI SDK.
3. Application defines ports; Infrastructure implements them.
4. Presentation routers and schemas never import Infrastructure implementations
   directly. `app/composition.py` is the single composition root that constructs
   adapters for HTTP dependencies.
5. Circular dependencies are prohibited.

These rules are enforced by review and by the automated static analysis and
tests that run in CI.
