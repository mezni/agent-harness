from dataclasses import dataclass
from typing import Any

from agent_platform.platform.client_context import (
    ClientContext,
    ClientContextResolver,
)
from agent_platform.platform.agent_router import AgentRouter


@dataclass(frozen=True)
class AgentExecutionContext:
    """Contains the information required for an agent execution."""

    client_id: str
    agent: dict[str, Any]
    client_context: ClientContext


class AgentExecutionContextBuilder:
    """Builds an execution context for a selected agent."""

    def __init__(
        self,
        router: AgentRouter,
        client_context_resolver: ClientContextResolver,
    ) -> None:
        self.router = router
        self.client_context_resolver = client_context_resolver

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
            raise LookupError(
                f"No eligible agent found for client "
                f"'{client_context.client_id}' "
                f"and capability '{capability}'"
            )

        return AgentExecutionContext(
            client_id=client_context.client_id,
            agent=agent,
            client_context=client_context,
        )
