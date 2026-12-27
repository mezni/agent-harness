import sys
from pathlib import Path

# Add project root to path so `agent_platform.*` imports work regardless of CWD
# __file__ resolves to the scripts/ directory; go up two levels to project root
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from agent_platform.platform.agent_registry import AgentRegistry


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
