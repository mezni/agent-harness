from enum import StrEnum


class AgentLifecycleState(StrEnum):
    DRAFT = "draft"
    VALIDATED = "validated"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    DISABLED = "disabled"


ALLOWED_TRANSITIONS: dict[
    AgentLifecycleState,
    frozenset[AgentLifecycleState],
] = {
    AgentLifecycleState.DRAFT: frozenset(
        {
            AgentLifecycleState.VALIDATED,
            AgentLifecycleState.DISABLED,
        }
    ),
    AgentLifecycleState.VALIDATED: frozenset(
        {
            AgentLifecycleState.ACTIVE,
            AgentLifecycleState.DRAFT,
            AgentLifecycleState.DISABLED,
        }
    ),
    AgentLifecycleState.ACTIVE: frozenset(
        {
            AgentLifecycleState.DEPRECATED,
            AgentLifecycleState.DISABLED,
        }
    ),
    AgentLifecycleState.DEPRECATED: frozenset(
        {
            AgentLifecycleState.DISABLED,
        }
    ),
    AgentLifecycleState.DISABLED: frozenset(),
}


def validate_transition(
    current: AgentLifecycleState,
    target: AgentLifecycleState,
) -> None:
    if target not in ALLOWED_TRANSITIONS[current]:
        raise ValueError(f"Invalid agent lifecycle transition: {current} -> {target}")
