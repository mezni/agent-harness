from pathlib import Path

from agent_platform.platform.agent_registry import AgentRegistry
from agent_platform.platform.agent_router import AgentRouter
from agent_platform.platform.audit_service import AuditService
from agent_platform.platform.client_context import (
    ClientContextResolver,
)
from agent_platform.platform.execution_context import (
    AgentExecutionContextBuilder,
)


def main() -> None:
    registry = AgentRegistry()
    router = AgentRouter(registry)

    resolver = ClientContextResolver()

    builder = AgentExecutionContextBuilder(
        router=router,
        client_context_resolver=resolver,
    )

    audit = AuditService(
        audit_file=Path("logs/platform-audit.jsonl")
    )

    context = builder.build(
        client_id="client-alpha",
        capability="security-review",
    )

    event = audit.record_event(
        event_type="agent.execution_context.created",
        client_id=context.client_id,
        details={
            "agent_id": context.agent["id"],
            "agent_version": context.agent["version"],
            "capability": "security-review",
        },
    )

    print("\n=== PLATFORM AUDIT DEMONSTRATION ===")
    print(f"Event: {event['event_type']}")
    print(f"Client: {event['client_id']}")
    print(f"Agent: {event['details']['agent_id']}")
    print(f"Timestamp: {event['timestamp']}")
    print("\nAudit event successfully recorded.")


if __name__ == "__main__":
    main()
