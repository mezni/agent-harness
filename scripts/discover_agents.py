import sys
import os

# Add project root to path so `app.*` imports work regardless of CWD
# Ensure the project root (parent of scripts/) is on sys.path
project_root = os.path.join(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from app.platform.agent_registry import AgentRegistry


def main() -> None:
    registry = AgentRegistry()

    print("\n=== ENTERPRISE AGENT DISCOVERY ===")

    print("\nRegistered Agents:")
    for agent in registry.list_agents():
        print(f"- {agent['name']} ({agent['id']})")

    print("\nSecurity Capability:")
    for agent in registry.find_by_capability("security-review"):
        print(f"- {agent['name']}")

    print("\nAgents supporting Client Alpha:")
    for agent in registry.find_by_client("client-alpha"):
        print(f"- {agent['name']}")

    print("\nActive Agents:")
    for agent in registry.list_active_agents():
        print(f"- {agent['name']}")


if __name__ == "__main__":
    main()
