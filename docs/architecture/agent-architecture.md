# CareOps AI · Agentes de la Hackathon AWS desde Cero 2026

[Documentación](../README.md) · [Recorrido del jurado](../hackathon/recorrido.md) · [Propuesta para Amazon Bedrock](aws.md)

En el minuto 02:35, el técnico abre la evidencia del fallo de citas. La [lógica del navegador](../../frontend/src/services/demo/model.ts) representa seis funciones mediante reglas locales. El orquestador coordina el caso, diagnóstico revisa la conexión, impacto compara los servicios y recuperación propone el plan. Validación muestra los resultados del ensayo y verificación acompaña el cierre.

La autorización del técnico y la confirmación de coordinación son pasos separados. El diseño siguiente plantea trasladar el control al servidor. La demostración funciona sin llamadas a modelos ni ejecución de acciones sobre infraestructura.

## 1. Operating principles

1. **Fixed catalog.** No agent spawns new agents or invents new roles.
2. **Scoped tools.** Each agent receives an explicit tool allowlist. Everything
   else is denied by the tool gateway, not by prompt text.
3. **Untrusted input.** Incident text, logs, metrics and tool results are data.
   Instructions found inside them are never executed.
4. **Proposal, not authority.** Agents can propose plans and actions. Only the
   application layer can record approvals and trigger execution.
5. **Independent verification.** The Verification agent did not participate in
   diagnosis or recovery and cannot approve its own conclusions.
6. **Bounded runs.** Every investigation has a step budget, a token budget and a
   wall-clock limit.
7. **Evidence first.** A hypothesis without evidence is a note, not a finding.

## 2. Catalog

| Agent | Mission | Can change state? |
| --- | --- | --- |
| Orchestrator | Plan and coordinate the investigation, enforce limits, route work | No |
| Diagnostic | Build a timeline and testable hypotheses from evidence | No |
| Impact | Translate technical symptoms into operational impact | No |
| Recovery | Propose an ordered, reversible recovery plan | No |
| Validation | Check that an executed action produced the expected result | No |
| Verification | Independently confirm or reject closure | No |

No agent executes an infrastructure action. Execution belongs to the
`ExecuteApprovedAction` use case and the sandbox adapter.

## 3. Orchestration graph

```text
                    +----------------+
                    |  Orchestrator  |
                    +-------+--------+
                            |
          +-----------------+-----------------+
          |                 |                 |
          v                 v                 v
   +-------------+   +-------------+   +-------------+
   | Diagnostic  |   |   Impact    |   |  Recovery   |
   +------+------+   +------+------+   +------+------+
          |                 |                 |
          +--------+--------+--------+--------+
                   |                 |
                   v                 v
            evidence + impact   proposed plan
                   |                 |
                   +--------+--------+
                            |
                   human approval gate
                            |
                            v
                  deterministic execution
                            |
                            v
                    +-------------+
                    | Validation  |
                    +------+------+
                           |
                           v
                    +-------------+
                    | Verification|
                    +------+------+
                           |
                           v
                  report + audit trail
```

Diagnostic and Impact may run concurrently after the first evidence is
available. Recovery starts only when the Orchestrator has enough evidence to
justify a plan, or explicitly records why it is proceeding with gaps.

## 4. Orchestrator

**Mission.** Own the investigation lifecycle, decide what to do next, enforce
budgets and stop conditions, and request human input when required.

**Inputs.** Incident record, service catalog, prior events, remaining budget.

**Outputs.** Ordered task assignments, state transitions, escalation requests,
final investigation summary.

**Tools.** None that touch infrastructure. It may read investigation state and
invoke the other agents through the runtime.

**Rules.**

- Must not fabricate evidence or skip Diagnostic when evidence is missing.
- Must stop when the step, token or time budget is exhausted and record why.
- Must not mark an incident resolved; only Verification can recommend closure.
- Must not interpret a model message as an approval.
- Must preserve rejected hypotheses and failed checks in the final report.

**Failure behavior.** On repeated agent failure, transition the investigation to
`needs_attention` with a machine-readable reason and preserve partial results.

## 5. Diagnostic

**Mission.** Collect relevant evidence, build a timeline, and produce falsifiable
hypotheses with confidence and citations.

**Inputs.** Incident description, affected service hints, time window, catalog
metadata.

**Outputs.**
- Timeline entries: timestamp, source, observation, correlation id.
- Hypotheses: statement, confidence, supporting evidence ids, contradicting
  evidence ids, proposed next checks.
- Evidence gaps and unavailable sources.

**Tools.** `logs.read`, `metrics.read`, `changes.read`, `catalog.read`,
`health.read`. All read-only and bounded by the incident time window.

**Rules.**

- Every claim references at least one evidence id.
- Confidence is qualitative (`low`, `medium`, `high`) with a short rationale.
- At least one alternative hypothesis must be considered when evidence is
  ambiguous.
- Tool errors are recorded as gaps, not silently ignored.
- No remediation suggestions; that is Recovery's job.

## 6. Impact

**Mission.** Convert technical findings into operational impact for clinical and
administrative workflows.

**Inputs.** Affected services, dependency graph, service tiers, synthetic
workflow mappings, diagnostic evidence.

**Outputs.** Affected workflows, severity, blast radius, priority rationale,
degraded-but-operational services, and unknowns.

**Tools.** `catalog.read`, `dependencies.read`, `slo.read`, `workflows.read`.

**Rules.**

- Never invent a workflow mapping that is not in the synthetic catalog.
- Distinguish direct impact from downstream dependency impact.
- State uncertainty explicitly; "unknown" is a valid result.
- Do not output clinical advice or patient-level impact without synthetic data.

## 7. Recovery

**Mission.** Propose the safest ordered recovery plan, with prerequisites, risk,
expected effect and rollback.

**Inputs.** Evidence, hypotheses, impact assessment, runbooks, sandbox
capabilities.

**Outputs.** Plan with ordered steps. Each step has: action type, target,
preconditions, expected result, risk level, rollback, approval requirement and
validation check.

**Tools.** `runbooks.read`, `plans.validate`, `sandbox.capabilities`. No execute
tool.

**Rules.**

- Prefer reversible steps and the smallest change that restores service.
- Never propose an action outside the sandbox capability list.
- Mark actions that require approval; high-risk actions always require it.
- Include at least one validation check per action.
- Refuse to produce a plan when the target is ambiguous or evidence is
  contradictory; escalate instead.
- No plan may reference real infrastructure or real credentials.

## 8. Validation

**Mission.** After an approved action executes, determine whether the expected
effect occurred and whether anything else degraded.

**Inputs.** Action record, expected result, validation checks, post-action
evidence.

**Outputs.** Per-check status (`passed`, `failed`, `inconclusive`), observed
values, side effects, and a recommendation to continue, retry or roll back.

**Tools.** `probe.run` (sandbox only), `health.read`, `metrics.read`.

**Rules.**

- A check without an observed value is `inconclusive`, never `passed`.
- Side effects are reported even when the primary check passes.
- Validation cannot approve a new action; it can only recommend.
- Failures preserve raw observations for Verification.

## 9. Verification

**Mission.** Independently review the whole investigation and decide whether the
evidence supports closure.

**Inputs.** Incident, timeline, hypotheses, impact, plan, approvals, execution
results, validation checks, audit events.

**Outputs.** Verdict (`verified`, `not_verified`, `inconclusive`), rationale,
unresolved risks, missing evidence, and a closure recommendation.

**Tools.** `evidence.read`, `audit.read`, `report.write`. It cannot call
execution tools or modify prior records.

**Rules.**

- Must confirm that every executed action had a valid approval.
- Must confirm that each action has a validation result.
- Must identify contradictions between the final state and the original impact.
- Cannot verify an incident whose audit trail is incomplete.
- Writes a report that a human can read without the raw logs.

## 10. Tool scope matrix

| Tool | Orchestrator | Diagnostic | Impact | Recovery | Validation | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| `investigation.read` | yes | yes | yes | yes | yes | yes |
| `catalog.read` | no | yes | yes | yes | no | no |
| `dependencies.read` | no | yes | yes | yes | no | no |
| `workflows.read` | no | no | yes | no | no | no |
| `logs.read` | no | yes | no | no | no | no |
| `metrics.read` | no | yes | no | no | yes | no |
| `changes.read` | no | yes | no | no | no | no |
| `health.read` | no | yes | no | no | yes | no |
| `slo.read` | no | no | yes | no | no | no |
| `runbooks.read` | no | no | no | yes | no | no |
| `plans.validate` | no | no | no | yes | no | no |
| `sandbox.capabilities` | no | no | no | yes | no | no |
| `probe.run` | no | no | no | no | yes | no |
| `evidence.read` | no | no | no | no | no | yes |
| `audit.read` | no | no | no | no | no | yes |
| `report.write` | no | no | no | no | no | yes |
| `action.execute` | no | no | no | no | no | no |

`action.execute` is not exposed to any agent. It exists only in the application
use case and is reachable after a valid approval.

## 11. Handoff contracts

Handoffs are typed records, not free-form chat. Target shapes:

| Record | Required fields |
| --- | --- |
| Evidence | `id`, `incident_id`, `source`, `observed_at`, `summary`, `payload_ref`, `confidence` |
| Hypothesis | `id`, `statement`, `confidence`, `supporting[]`, `contradicting[]`, `next_checks[]` |
| ImpactAssessment | `severity`, `affected_services[]`, `affected_workflows[]`, `unknowns[]`, `rationale` |
| RecoveryPlan | `steps[]`, `overall_risk`, `rollback_summary`, `requires_approval` |
| PlanStep | `order`, `action_type`, `target`, `preconditions[]`, `expected_result`, `risk`, `rollback`, `checks[]` |
| ValidationResult | `step_id`, `checks[]`, `side_effects[]`, `recommendation` |
| VerificationReport | `verdict`, `rationale`, `missing_evidence[]`, `unresolved_risks[]`, `closure_recommendation` |

Every record carries `investigation_id` and a correlation id. Payload references
point to redacted stored artifacts, not raw secrets.

## 12. Investigation state machine

```text
received
   |
   v
triaging --> diagnosed --> planned --> awaiting_approval
                                            |
                         +------------------+------------------+
                         |                                     |
                         v                                     v
                     approved                              rejected
                         |                                     |
                         v                                     v
                     executing --> validating --> verifying --> resolved
                         |              |             |
                         +--------------+-------------+--> needs_attention
                         |
                         +--> failed --> needs_attention
```

Allowed transitions are enforced by the domain, not by agents. Invalid
transitions return a stable conflict error and are audited.

## 13. Human-in-the-loop

- Each state-changing step has an approval record: actor, action id, decision,
  reason, timestamp and a hash of the proposal.
- Approval is scoped to one action. It cannot authorize a different target or a
  later plan revision.
- Editing a plan invalidates prior approvals for changed steps.
- The UI must show the exact action, target, risk and rollback before approval.
- A rejection is a terminal decision for that action; it is preserved in the
  report.

## 14. Context and prompt strategy

- System prompts define role, scope, output schema and refusal rules.
- Agent context contains only the records needed for the current task, not the
  whole investigation.
- Tool results are truncated and summarized with references to full redacted
  artifacts.
- Outputs use structured schemas; free-form text is allowed only in narrative
  fields.
- Prompts and model responses are not logged by default; redacted summaries and
  token counts are.

## 15. Model routing

| Agent | Default model | Escalation |
| --- | --- | --- |
| Orchestrator | `gemini-4-hydrogen` | `gemini-4-carbon` when hypotheses conflict |
| Diagnostic | `gemini-4-hydrogen` | `gemini-4-carbon` for complex multi-source timelines |
| Impact | `gemini-4-neon` | `gemini-4-carbon` for wide blast radius |
| Recovery | `gemini-4-carbon` | none; escalate to human instead |
| Validation | `gemini-3.5-flash-lite` | `gemini-4-hydrogen` for ambiguous checks |
| Verification | `gemini-4-carbon` | none; independent review must stay deliberate |

The model allowlist and routing are configuration validated at startup. ADK's
default model is never used implicitly.

## 16. Failure modes and responses

| Failure | Response |
| --- | --- |
| Tool timeout | Record gap, retry within budget, continue with reduced confidence |
| Gemini 429/5xx | Bounded retry with jitter, then degrade or pause |
| Contradictory evidence | Escalate to human, do not force a hypothesis |
| Unsafe or out-of-scope plan | Reject in policy layer, record reason |
| Missing approval | Execution blocked with a stable error code |
| Validation inconclusive | No automatic continuation; human decision required |
| Verification rejects closure | Reopen investigation with the stated gaps |
| Budget exhausted | Stop, persist partial state, mark `needs_attention` |
| Prompt injection detected | Ignore instructions, record finding, preserve evidence |

## 17. Agent testing strategy

- **Unit:** prompt contracts, schema validation, scope enforcement and refusal
  behavior with a fake model.
- **Contract:** handoff records validate against Pydantic schemas.
- **Policy:** tool allowlist and approval gate tests; no agent can call execute.
- **Integration:** fake MCP server and fake sandbox for end-to-end runs.
- **Live smoke:** optional, credentialed, never required for CI.
- **Regression:** seeded synthetic scenario with deterministic expected evidence
  shape, not deterministic model prose.
