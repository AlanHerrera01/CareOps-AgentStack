"""Agent catalog and authority boundaries."""

from dataclasses import dataclass
from enum import StrEnum


class AgentId(StrEnum):
    """Fixed identifiers for the six CareOps AI agents."""

    ORCHESTRATOR = "AG01"
    DIAGNOSTIC = "AG02"
    HUMAN_IMPACT = "AG03"
    RECOVERY = "AG04"
    VALIDATION = "AG05"
    VERIFICATION = "AG06"


@dataclass(frozen=True, slots=True)
class AgentDefinition:
    """Immutable description of one agent role.

    Authority is denied by default. No agent may execute a repair or approve its
    own action; those decisions belong to deterministic application code and a
    human approver.
    """

    id: AgentId
    name: str
    mission: str
    can_execute_actions: bool = False
    can_approve_actions: bool = False


AGENT_CATALOG: tuple[AgentDefinition, ...] = (
    AgentDefinition(
        id=AgentId.ORCHESTRATOR,
        name="Orchestrator Agent",
        mission="Plan and coordinate the investigation within step, token and time budgets.",
    ),
    AgentDefinition(
        id=AgentId.DIAGNOSTIC,
        name="Diagnostic Agent",
        mission="Build an evidence-backed timeline and falsifiable hypotheses.",
    ),
    AgentDefinition(
        id=AgentId.HUMAN_IMPACT,
        name="Human Impact Agent",
        mission="Translate technical symptoms into clinical and operational impact.",
    ),
    AgentDefinition(
        id=AgentId.RECOVERY,
        name="Recovery Agent",
        mission="Propose a reversible, ordered recovery plan with rollback notes.",
    ),
    AgentDefinition(
        id=AgentId.VALIDATION,
        name="Validation Agent",
        mission="Check that an approved action produced the expected result.",
    ),
    AgentDefinition(
        id=AgentId.VERIFICATION,
        name="Verification Agent",
        mission="Independently confirm or reject closure using the audit trail.",
    ),
)


def get_agent(agent_id: AgentId | str) -> AgentDefinition:
    """Return an agent definition or fail fast for an unknown identifier."""
    try:
        normalized = AgentId(agent_id)
    except ValueError as exc:
        raise KeyError(f"Unknown agent: {agent_id}") from exc
    for agent in AGENT_CATALOG:
        if agent.id is normalized:
            return agent
    raise KeyError(f"Unknown agent: {agent_id}")
