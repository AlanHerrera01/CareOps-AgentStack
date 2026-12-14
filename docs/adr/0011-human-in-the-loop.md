# ADR-0011: Human approval for state-changing actions

- **Status:** Accepted
- **Date:** 2026-12-12
- **Deciders:** CareOps AI team
- **Related:** [Agent architecture](../architecture/agent-architecture.md), [Threat model](../security/threat-model.md)

## Context

The system proposes recovery actions based on probabilistic model output. In a
healthcare IT context, an incorrect restart, failover or secret rotation can
extend an outage. The demo must show agents that are useful without giving them
authority to act on their own.

## Decision

- Every state-changing action requires an explicit human approval.
- Approval is scoped to one plan step and one plan revision.
- The approval record stores actor, decision, reason, timestamp, proposal hash
  and correlation id.
- Changing a plan invalidates approvals for changed steps.
- The approval actor comes from the authenticated principal, never from a request
  body. In demo mode it is a clearly labeled synthetic identity.
- No agent has an execute tool. Execution is a deterministic application use case.
- An `ExecuteApprovedAction` use case verifies the approval, step revision,
  idempotency key and sandbox policy before calling the sandbox adapter.
- Rejected actions cannot execute through any endpoint.
- Verification is independent of diagnosis and recovery and cannot approve its own
  conclusions.
- The UI shows the exact target, risk, expected result and rollback before asking
  for approval.

## Consequences

### Positive

- A compromised or hallucinating model cannot change state on its own.
- Approvals are attributable and auditable.
- Plan revisions cannot reuse stale approvals.
- The demo clearly demonstrates a safe human-AI workflow.

### Negative / trade-offs

- The flow is slower than autonomous remediation.
- Approval fatigue is possible if plans have too many trivial steps.
- Demo-grade identity is not a production authorization control.
- Rejections and revisions add state to manage.

### Follow-up

- Implement RBAC with a separate `approver` role.
- Add a no-self-approval rule for the same principal.
- Add approval expiry.
- Test that editing a plan invalidates prior approvals.

## Alternatives considered

| Alternative | Why rejected |
| --- | --- |
| Autonomous execution for low-risk steps | No safe risk classification yet; unacceptable demo message |
| One approval for the whole plan | Too coarse; a later edit could hide a new action |
| Model-based approval | Circular and unauditable |
| Approval in prompt text | Not a security control and not attributable |
| No approvals, sandbox only | Sandbox reduces blast radius but does not provide accountability |

## References

- [Agent architecture](../architecture/agent-architecture.md)
- [Threat model](../security/threat-model.md)
- [Data model](../architecture/data-model.md)
- [API contract](../api/api-contract.md)
