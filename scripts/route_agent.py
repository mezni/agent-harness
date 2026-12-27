from agent_platform.platform.agent_registry import AgentRegistry
from agent_platform.platform.agent_router import AgentRouter


def main() -> None:
    registry = AgentRegistry()
    router = AgentRouter(registry)

    client_id = "client-alpha"
    capability = "security-review"

    agent = router.route(
        client_id=client_id,
        capability=capability,
    )

    print("\n=== ENTERPRISE AGENT ROUTING ===")
    print(f"Client: {client_id}")
    print(f"Requested capability: {capability}")

    if agent is None:
        print("No eligible agent found.")
        return

    print(f"Selected agent: {agent['name']}")
    print(f"Agent ID: {agent['id']}")
    print(f"Agent version: {agent['version']}")


if __name__ == "__main__":
    main()
