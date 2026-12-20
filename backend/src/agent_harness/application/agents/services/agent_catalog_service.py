from agent_harness.domains.agents.definitions.schema import (
    AgentDefinition,
)
from agent_harness.domains.agents.registry.registry import AgentRegistry


class AgentCatalogService:
    def __init__(self, registry: AgentRegistry) -> None:
        self._registry = registry

    def list_agents(self) -> tuple[AgentDefinition, ...]:
        return self._registry.list_definitions()

    def get_agent(
        self,
        agent_id: str,
        version: str,
    ) -> AgentDefinition:
        return self._registry.get(agent_id, version)

    def get_agent_instructions(
        self,
        agent_id: str,
        version: str,
    ) -> str:
        return self._registry.get_instructions(agent_id, version)
