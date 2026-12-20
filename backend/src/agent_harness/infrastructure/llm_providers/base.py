from typing import Protocol

from agent_harness.core.contracts.model_client import (
    ModelRequest,
    ModelResponse,
)


class LLMProvider(Protocol):
    @property
    def name(self) -> str:
        ...

    async def complete(
        self,
        request: ModelRequest,
    ) -> ModelResponse:
        ...
