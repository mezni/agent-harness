from dataclasses import dataclass
from typing import Any

from agent_platform.platform.agent_router import AgentRouter
from agent_platform.platform.audit_service import AuditService
from agent_platform.platform.client_context import (
    ClientContext,
    ClientContextResolver,
)


@dataclass(frozen=True)
class AgentExecutionContext:
    """Contains the information required for an agent execution."""

    client_id: str
    agent: dict[str, Any]
    client_context: ClientContext


class AgentExecutionContextBuilder:
    """Builds and audits an execution context for an agent."""

    def __init__(
        self,
        router: AgentRouter,
        client_context_resolver: ClientContextResolver,
        audit_service: AuditService | None = None,
    ) -> None:
        self.router = router
        self.client_context_resolver = client_context_resolver
        self.audit_service = audit_service

    def build(
        self,
        client_id: str,
        capability: str,
    ) -> AgentExecutionContext:
        """Resolve an agent and its associated client context."""

        client_context = self.client_context_resolver.resolve(client_id)

        agent = self.router.route(
            client_id=client_context.client_id,
            capability=capability,
        )

        if agent is None:
            if self.audit_service:
                self.audit_service.record_event(
                    event_type="agent.routing.failed",
                    client_id=client_context.client_id,
                    details={
                        "capability": capability,
                        "reason": "no_eligible_agent",
                    },
                )

            raise LookupError(
                f"No eligible agent found for client "
                f"'{client_context.client_id}' "
                f"and capability '{capability}'"
            )

        if self.audit_service:
            self.audit_service.record_event(
                event_type="agent.execution_context.created",
                client_id=client_context.client_id,
                details={
                    "agent_id": agent["id"],
                    "agent_version": agent["version"],
                    "capability": capability,
                },
            )

        return AgentExecutionContext(
            client_id=client_context.client_id,
            agent=agent,
            client_context=client_context,
        )
