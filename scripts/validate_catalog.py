from pathlib import Path

import yaml


ROOT_DIR = Path(__file__).resolve().parents[1]
CATALOG_FILE = ROOT_DIR / "catalog/agents/agents.yaml"


def validate_catalog() -> None:
    with CATALOG_FILE.open(encoding="utf-8") as file:
        catalog = yaml.safe_load(file)

    if catalog.get("kind") != "AgentCatalog":
        raise ValueError("Invalid catalog kind")

    agents = catalog.get("agents", [])

    if not agents:
        raise ValueError("Agent catalog is empty")

    agent_ids = set()

    for agent in agents:
        required_fields = [
            "id",
            "name",
            "version",
            "owner",
            "capabilities",
            "definition",
            "supported_clients",
            "status",
        ]

        for field in required_fields:
            if not agent.get(field):
                raise ValueError(
                    f"Agent {agent.get('id', '<unknown>')} "
                    f"is missing required field: {field}"
                )

        if agent["id"] in agent_ids:
            raise ValueError(f"Duplicate agent ID: {agent['id']}")

        agent_ids.add(agent["id"])

        definition_path = ROOT_DIR / agent["definition"]

        if not definition_path.is_file():
            raise ValueError(f"Agent definition not found: {agent['definition']}")

    print(f"Catalog validation successful: {len(agents)} agents found.")


if __name__ == "__main__":
    validate_catalog()
