from typing import Protocol

from agent_harness.core.execution.contracts import AgentExecutor


class AgentFrameworkAdapter(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def version(self) -> str: ...

    def create_executor(self) -> AgentExecutor: ...


__all__ = ["AgentFrameworkAdapter", "AgentExecutor"]
