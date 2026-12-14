# CareOps AI · Requisitos para la Hackathon AWS desde Cero 2026

La [ficha para el jurado](../hackathon/submission.md) describe el alcance demostrable. Los requisitos siguientes incluyen la evolución del prototipo hacia una plataforma con agentes, autorización y persistencia en el servidor. Consulta la [arquitectura AWS](../architecture/aws.md) para identificar las integraciones pendientes.

> **Data policy.** All incidents, services, logs, metrics and identities used by
> the project are synthetic. CareOps AI is not a medical device, does not provide
> clinical advice and is not intended for production use.

## 1. Problem statement

Healthcare IT teams must restore clinical and administrative systems quickly when
an interface, identity service, network segment or third-party dependency fails.
Under time pressure they must answer four questions:

1. What changed, and which evidence is trustworthy?
2. Which clinical and operational workflows are affected?
3. What is the safest recovery sequence, and who approves it?
4. Did the recovery actually work, and can we prove it afterwards?

CareOps AI investigates a synthetic incident, builds an evidence-backed picture
of impact, proposes a recovery plan, and coordinates approval, execution in a
sandbox and independent verification. Humans keep authority over every
state-changing action.

## 2. Goals

- Demonstrate a specialized multi-agent system, not a generic chatbot.
- Make evidence, hypotheses, impact, plans and verification traceable end to end.
- Enforce a human approval gate before any state-changing action.
- Exercise MCP tools with least privilege and isolated sandboxes.
- Provide a clear bilingual (Spanish/English) operator experience.
- Keep the architecture defensible under security review and demo time limits.

## 3. Non-goals

- Real EHR, PACS, LIS, pharmacy or identity-provider integration.
- Real patient, employee or institutional data.
- Autonomous remediation of real infrastructure.
- Clinical decision support or diagnosis.
- Multi-tenant SaaS, billing or organization management.
- Mobile applications.
- Production-grade identity federation in the first demo iteration.
- Regulatory certification (HIPAA, GDPR, MDR or equivalent).

## 4. Users and roles

| Role | Responsibility | Demo behavior |
| --- | --- | --- |
| Operator | Starts an investigation, reviews evidence and impact | Can trigger runs and read results |
| Approver | Accepts or rejects a proposed recovery action | Required for state-changing steps |
| Administrator | Configures models, tools, sandboxes and limits | Local/demo only |
| Demo viewer | Observes the investigation and final report | Read-only |

Roles are documented now and enforced when authentication is implemented. The
hackathon demo may use a fixed local operator identity, but the approval record
must still capture who approved, what was approved and why.

## 5. Functional requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-01 | The system exposes a health endpoint with service, version and environment | Done (01.3) |
| FR-02 | The UI shows backend connectivity and supports Spanish/English | Done (01.4) |
| FR-03 | The system loads a synthetic service catalog with dependencies and tiers | Done (01.9–01.10) |
| FR-04 | An operator can open a synthetic incident and start an investigation | Must |
| FR-05 | Diagnostic agents collect evidence from read-only MCP tools and build a timeline | Must |
| FR-06 | The system records hypotheses with confidence, supporting and contradicting evidence | Must |
| FR-07 | The system maps affected services to operational impact and priority | Must |
| FR-08 | The system proposes an ordered recovery plan with risk and rollback notes | Must |
| FR-09 | Every state-changing action requires an explicit human approval | Must |
| FR-10 | Approved actions execute only in a sandbox against synthetic targets | Must |
| FR-11 | Validation checks compare expected and observed results after each action | Must |
| FR-12 | An independent verification agent confirms or rejects closure | Must |
| FR-13 | The system produces an audit trail and a final incident report | Must |
| FR-14 | The UI shows the investigation timeline, impact graph and approval state | Should |
| FR-15 | The UI streams progress events without requiring a page reload | Should |
| FR-16 | The system supports a seeded demo scenario that is reproducible | Should |
| FR-17 | The system exposes an MCP server with scoped, read-only tools plus sandbox control | Should |
| FR-18 | The system can run offline with local Docker sandboxes and without Gemini | Could |

## 6. Non-functional requirements

| ID | Requirement | Target |
| --- | --- | --- |
| NFR-01 | Synthetic data only; no real identifiers in requests, logs or fixtures | Mandatory |
| NFR-02 | Secrets never reach the browser, logs, Git or error responses | Mandatory |
| NFR-03 | Least privilege for agents, MCP tools, sandboxes and containers | Mandatory |
| NFR-04 | Human approval for all state-changing actions | Mandatory |
| NFR-05 | Append-only audit trail for investigations, approvals and executions | Mandatory |
| NFR-06 | Startup validation of configuration; no silent insecure fallback | Mandatory |
| NFR-07 | Clean Architecture dependency rule with no circular imports | Mandatory |
| NFR-08 | Backend coverage at least 95% with branch coverage | Mandatory |
| NFR-09 | Frontend coverage at least 90% statements/lines, 80% branches, 95% functions | Mandatory |
| NFR-10 | Read API p95 latency below 300 ms on the demo dataset | Target |
| NFR-11 | A full synthetic investigation completes within 90 seconds in the demo | Target |
| NFR-12 | Structured JSON logs with correlation identifiers and redaction | Mandatory |
| NFR-13 | Bilingual ES/EN UI with persisted language choice | Mandatory |
| NFR-14 | Keyboard-accessible primary flows and visible focus states | Target |
| NFR-15 | Containers run non-root, read-only and without the Docker socket | Mandatory |
| NFR-16 | CI runs lint, types, unit tests, coverage, build and E2E | Mandatory |
| NFR-17 | External integrations degrade explicitly when credentials are absent | Mandatory |
| NFR-18 | The demo runs on a laptop with the existing Compose stack | Target |

## 7. Constraints and assumptions

- Python 3.12.10 and Node.js 24.22.3, with exact-pinned dependencies.
- Backend: FastAPI, Pydantic, SQLAlchemy, SQLite, HTTPX; AI: Gemini and Python
  ADK; tools: MCP; sandboxes: Sandcovery or local Docker fallback.
- Frontend: React, TypeScript, Vite, Tailwind, shadcn/ui, i18next, Lucide,
  React Flow and Recharts.
- The backend is the only component that talks to Gemini, MCP servers and
  sandboxes.
- Sandcovery requires a hosted API key and provider credentials; the Docker
  fallback must work offline.
- The backend container never mounts the Docker socket.
- Gemini availability, quotas and model names may change during the hackathon;
  the system must fail clearly and remain demonstrable with a fake model adapter.

## 8. Acceptance criteria for the integrated platform

- [ ] A synthetic incident can be investigated from the UI end to end.
- [ ] The timeline shows evidence with source and timestamp.
- [ ] At least one hypothesis is supported and one alternative is rejected.
- [ ] Impact is expressed in operational terms, not only technical symptoms.
- [ ] A recovery plan lists ordered steps, risk and rollback.
- [ ] Execution is impossible without an approval record.
- [ ] Actions run in a sandbox and cannot reach real infrastructure.
- [ ] Validation and verification results are visible and auditable.
- [ ] The final report includes evidence, decisions, actions and outcome.
- [ ] The UI is fully bilingual and usable without reading logs.
- [ ] All quality gates pass locally; remote CI status is reported truthfully.
- [ ] No secret, real credential or patient data is present in the repository.

## 9. Original implementation plan and traceability

| Phase | Delivers | Requirements |
| --- | --- | --- |
| 01.1–01.2 | Environment and repository baseline | NFR-07, NFR-16 |
| 01.3 | Health API and configuration | FR-01, NFR-06, NFR-12 |
| 01.4 | Frontend shell and i18n | FR-02, NFR-13 |
| 01.5 | Hardened containers | NFR-15, NFR-18 |
| 01.6 | Quality gates and E2E | NFR-08, NFR-09, NFR-16 |
| 01.7 | Integration research | NFR-17 |
| 01.8 | Requirements, architecture, ADRs, API and threat model | All |
| 01.9 | Catalog/incident domain model, SQLite persistence and synthetic seed | FR-03, NFR-06, NFR-07, NFR-08 |
| 01.10 | Read-only catalog and incident API with cursor pagination | FR-03, NFR-08, NFR-10 |
| 01.11+ | Incident creation, agents, MCP tools, sandbox and UI features | FR-04…FR-18 |

## 10. Glossary

| Term | Meaning |
| --- | --- |
| Incident | A synthetic disruption with a start time, severity and affected services |
| Investigation | One orchestrated run that gathers evidence and produces a report |
| Evidence | A timestamped observation from a tool, with source and confidence |
| Hypothesis | A falsifiable explanation for the incident, linked to evidence |
| Impact | The operational consequence for clinical or administrative workflows |
| Recovery plan | Ordered actions with risk, prerequisites and rollback |
| Approval | A human decision that authorizes a specific action |
| Validation | A check that an executed action produced the expected effect |
| Verification | Independent review that confirms or rejects incident closure |
| Sandbox | An isolated, disposable environment for synthetic execution |
| MCP | Model Context Protocol, used to expose scoped tools to agents |
