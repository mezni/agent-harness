from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from agent_harness.domains.identity.identity_context import IdentityContext


@dataclass(frozen=True, slots=True)
class AgentExecutionContext:
    execution_id: UUID
    agent_id: str
    agent_version: str

    identity: IdentityContext

    input_data: dict[str, Any]

    correlation_id: UUID | None = None

    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def create(
        cls,
        agent_id: str,
        agent_version: str,
        identity: IdentityContext,
        input_data: dict[str, Any],
        correlation_id: UUID | None = None,
    ) -> "AgentExecutionContext":
        return cls(
            execution_id=uuid4(),
            agent_id=agent_id,
            agent_version=agent_version,
            identity=identity,
            input_data=input_data,
            correlation_id=correlation_id,
        )
