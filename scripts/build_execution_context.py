from pathlib import Path

from agent_platform.platform.audit_service import AuditService
from agent_platform.platform.agent_registry import AgentRegistry
from agent_platform.platform.agent_router import AgentRouter
from agent_platform.platform.client_context import (
    ClientContextResolver,
)
from agent_platform.platform.execution_context import (
    AgentExecutionContextBuilder,
)


def main() -> None:
    registry = AgentRegistry()
    router = AgentRouter(registry)

    context_resolver = ClientContextResolver()
    audit_service = AuditService(audit_file=Path("logs/platform-audit.jsonl"))

    builder = AgentExecutionContextBuilder(
        router=router,
        client_context_resolver=context_resolver,
        audit_service=audit_service,
    )

    execution_context = builder.build(
        client_id="client-alpha",
        capability="security-review",
    )

    print("\n=== AGENT EXECUTION CONTEXT ===")
    print(f"Client: {execution_context.client_id}")
    print(f"Agent: {execution_context.agent['name']}")
    print(f"Agent ID: {execution_context.agent['id']}")
    print(
        "Capabilities:",
        ", ".join(execution_context.agent["capabilities"]),
    )
    print("\nClient Rules Loaded:")
    print(execution_context.client_context.rules[:300])
    print("\nExecution context successfully created.")


if __name__ == "__main__":
    main()
