# ADR 0006 — AWS as the target infrastructure (not created in Phase 01)

- Status: Accepted (target)
- Date: 2026-12-13

## Context

This is the AWS Hackathon Edition. The architecture must be credible on AWS
without creating billable resources, using root credentials or committing
infrastructure before it can be reviewed. Amazon Bedrock is currently blocked, so
no AWS service is exercised in Phase 01.

## Decision

Document the intended AWS topology and build Phase 01 so it can move there
without rewriting business logic.

Target topology (later phases):

| Concern | Target service | Notes |
| --- | --- | --- |
| Frontend | S3 + CloudFront | static Vite build, HTTPS, cache invalidation |
| Backend API | ECS Fargate behind ALB | same container image as local Compose |
| Agent jobs | ECS tasks / SQS workers | long-running analysis off the request path |
| State | DynamoDB | incidents, hypotheses, approvals, audit trail |
| Evidence | S3 | synthetic artifacts and reports, versioned |
| AI | Amazon Bedrock | behind the existing `LLMProvider` port |
| Secrets | AWS Secrets Manager | provider keys and signing material |
| Observability | CloudWatch | JSON logs, metrics, alarms |
| Infrastructure as code | Terraform or AWS CDK | chosen in a later ADR |

Phase 01 constraints:

- no AWS resource is created;
- no AWS credentials are used;
- no root account access;
- no paid service is enabled;
- Boto3 is not a Phase 01 runtime dependency. It is added when the first AWS
  adapter is implemented.

## Consequences

### Positive

- The local stack maps cleanly to managed AWS services.
- Provider and storage ports keep AWS-specific code at the edge.
- No cloud spend or security exposure during Phase 01.

### Negative / accepted trade-offs

- The AWS topology is unverified until a later phase.
- Container and IAM design must be reviewed before deployment.
- Bedrock availability remains an external dependency.

## Follow-up

Before any deployment: threat model, least-privilege IAM, cost budget, data
classification, and a synthetic-data-only guardrail must be approved.
