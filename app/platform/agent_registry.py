from pathlib import Path
from typing import Any

import yaml


ROOT_DIR = Path(__file__).resolve().parents[2]
CATALOG_FILE = ROOT_DIR / "catalog/agents/agents.yaml"


class AgentRegistry:
    """Provides discovery operations over the agent catalog."""

    def __init__(self, catalog_path: Path = CATALOG_FILE) -> None:
        self.catalog_path = catalog_path
        self.agents = self._load_catalog()

    def _load_catalog(self) -> list[dict[str, Any]]:
        if not self.catalog_path.is_file():
            raise FileNotFoundError(
                f"Agent catalog not found: {self.catalog_path}"
            )

        with self.catalog_path.open(encoding="utf-8") as file:
            catalog = yaml.safe_load(file)

        if not isinstance(catalog, dict):
            raise ValueError("Invalid agent catalog")

        agents = catalog.get("agents")

        if not isinstance(agents, list):
            raise ValueError("Catalog must contain an agents list")

        return agents

    def list_agents(self) -> list[dict[str, Any]]:
        """Return all registered agents."""
        return self.agents.copy()

    def get_agent(self, agent_id: str) -> dict[str, Any] | None:
        """Find an agent by its unique ID."""
        for agent in self.agents:
            if agent["id"] == agent_id:
                return agent

        return None

    def find_by_capability(
        self,
        capability: str,
    ) -> list[dict[str, Any]]:
        """Find agents that provide a specific capability."""
        return [
            agent
            for agent in self.agents
            if capability in agent.get("capabilities", [])
        ]

    def find_by_client(
        self,
        client_id: str,
    ) -> list[dict[str, Any]]:
        """Find agents supporting a particular client."""
        return [
            agent
            for agent in self.agents
            if client_id in agent.get("supported_clients", [])
        ]

    def list_active_agents(self) -> list[dict[str, Any]]:
        """Return agents with active lifecycle status."""
        return [
            agent
            for agent in self.agents
            if agent.get("status") == "active"
        ]
