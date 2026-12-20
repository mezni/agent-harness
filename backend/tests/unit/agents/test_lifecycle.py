import pytest

from agent_harness.domains.agents.lifecycle import (
    AgentLifecycleState,
    validate_transition,
)


def test_valid_agent_activation() -> None:
    validate_transition(
        AgentLifecycleState.VALIDATED,
        AgentLifecycleState.ACTIVE,
    )


def test_invalid_agent_activation() -> None:
    with pytest.raises(ValueError):
        validate_transition(
            AgentLifecycleState.DRAFT,
            AgentLifecycleState.ACTIVE,
        )
