from agent_harness.core.contracts.agent_framework import (
    AgentExecutor,
)
from agent_harness.core.contracts.model_client import ModelClient
from agent_harness.infrastructure.agent_frameworks.langgraph.executor import (
    LangGraphAgentExecutor,
)


class LangGraphAdapter:
    name = "langgraph"
    version = "1"

    def __init__(self, model_client: ModelClient) -> None:
        self._model_client = model_client

    def create_executor(self) -> AgentExecutor:
        return LangGraphAgentExecutor(
            model_client=self._model_client,
        )
