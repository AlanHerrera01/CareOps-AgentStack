# Agent catalog and authority boundaries

Phase 01 declares the six agents as immutable domain definitions. It does **not**
implement agent execution, tool use or model calls. The catalog exists to fix
responsibilities and authority before any behavior is added.

## The six agents

| ID | Name | Mission | Executes actions | Approves actions |
| --- | --- | --- | --- | --- |
| AG01 | Orchestrator | Plan and coordinate the investigation within step, token and time budgets. | No | No |
| AG02 | Diagnostic | Build an evidence-backed timeline and falsifiable hypotheses. | No | No |
| AG03 | Human Impact | Translate technical symptoms into clinical and operational impact. | No | No |
| AG04 | Recovery | Propose a reversible, ordered recovery plan with rollback notes. | No | No |
| AG05 | Validation | Check that an approved action produced the expected result. | No | No |
| AG06 | Verification | Independently confirm or reject closure using the audit trail. | No | No |

The catalog is defined in `backend/app/domain/agents/catalog.py`. Every agent
defaults to `can_execute_actions=False` and `can_approve_actions=False`.

## Separation of duties

1. **No agent executes a repair.** Execution belongs to deterministic application
   code after explicit human approval.
2. **No agent approves its own action.** Approval is a human decision recorded in
   the audit trail.
3. **Proposal and verification are separate.** AG04 proposes, AG05 validates the
   result, AG06 independently verifies closure.
4. **Orchestration is bounded.** AG01 coordinates but cannot expand its own
   budget or grant authority.

## Phase 01 test

`backend/tests/test_agents.py` asserts that the catalog contains exactly AG01–AG06
and that no agent can execute or approve actions. `backend/tests/test_architecture.py`
asserts the domain stays free of frameworks and vendor SDKs.

## Out of scope for Phase 01

- Prompt design, tool permissions and sandbox execution.
- Persistence of incidents, hypotheses and approvals.
- Real provider calls.
- Human approval UI and audit storage.

These arrive in later phases only after the approval and audit model is reviewed.
