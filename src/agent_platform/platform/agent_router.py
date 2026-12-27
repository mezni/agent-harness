from typing import Any

from agent_platform.platform.agent_registry import AgentRegistry


class AgentRouter:
    """Selects an eligible agent for a client capability."""

    def __init__(self, registry: AgentRegistry) -> None:
        self.registry = registry

    def route(
        self,
        client_id: str,
        capability: str,
    ) -> dict[str, Any] | None:
        """Return the first active agent matching client and capability."""

        candidates = self.registry.find_by_client(client_id)

        for agent in candidates:
            if agent.get("status") == "active" and capability in agent.get(
                "capabilities", []
            ):
                return agent

        return None
