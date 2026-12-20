from typing import Protocol

from agent_harness.core.execution.context import AgentExecutionContext
from agent_harness.core.execution.results import AgentExecutionResult
from agent_harness.domains.agents.definitions.schema import AgentDefinition


class AgentExecutor(Protocol):
    async def execute(
        self,
        definition: AgentDefinition,
        instructions: str,
        context: AgentExecutionContext,
    ) -> AgentExecutionResult: ...

    async def cancel(
        self,
        execution_id: str,
    ) -> None: ...
