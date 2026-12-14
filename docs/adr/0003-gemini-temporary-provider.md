# ADR 0003 — Gemini as a temporary provider while Bedrock is blocked

- Status: Accepted (temporary)
- Date: 2026-12-13

## Context

Amazon Bedrock is the strategic provider for this AWS edition, but the current
account cannot access it (access error 002). Waiting for the block to clear would
stall the hackathon. The platform still needs a concrete provider for later
phases.

## Decision

Use **Google Gemini** as a temporary analysis provider for upcoming phases, and
keep **Amazon Bedrock** as the target provider.

Phase 01 constraints:

- No real model calls are implemented or performed.
- The Gemini adapter only validates configuration and fails explicitly if
  generation is attempted.
- The Bedrock adapter exists as a placeholder with the same contract.
- Provider selection is configuration-only (`LLM_PROVIDER=gemini|bedrock|fake`).
- API keys are read from the environment and never committed or baked into images.

This decision is explicitly temporary. It does not change business logic, the
agent catalog or the health contract.

## Consequences

### Positive

- Unblocks later phases without waiting on AWS account support.
- Preserves the strategic Bedrock path.
- Keeps Phase 01 honest: nothing pretends a provider is active.

### Negative / accepted trade-offs

- Two provider paths must eventually be maintained.
- Gemini credentials become an operational dependency for later phases.
- Prompt behavior may differ between providers; evaluation must be redone when
  Bedrock is enabled.

## Exit criteria

This ADR is superseded when Bedrock access is granted, the Bedrock adapter is
implemented and verified, and a Bedrock-based evaluation passes.
