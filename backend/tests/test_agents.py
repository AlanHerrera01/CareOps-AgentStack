"""Agent catalog and authority boundary tests."""

import pytest

from app.domain.agents.catalog import AGENT_CATALOG, AgentId, get_agent


def test_catalog_contains_the_six_fixed_agents() -> None:
    assert [agent.id for agent in AGENT_CATALOG] == [
        AgentId.ORCHESTRATOR,
        AgentId.DIAGNOSTIC,
        AgentId.HUMAN_IMPACT,
        AgentId.RECOVERY,
        AgentId.VALIDATION,
        AgentId.VERIFICATION,
    ]
    assert len({agent.id for agent in AGENT_CATALOG}) == 6
    assert all(agent.name for agent in AGENT_CATALOG)
    assert all(agent.mission for agent in AGENT_CATALOG)


def test_no_agent_can_execute_or_approve_actions() -> None:
    assert all(agent.can_execute_actions is False for agent in AGENT_CATALOG)
    assert all(agent.can_approve_actions is False for agent in AGENT_CATALOG)


def test_get_agent_accepts_enum_and_string() -> None:
    assert get_agent(AgentId.ORCHESTRATOR).id is AgentId.ORCHESTRATOR
    assert get_agent("AG04").id is AgentId.RECOVERY


def test_get_agent_rejects_unknown_identifiers() -> None:
    with pytest.raises(KeyError):
        get_agent("AG99")
