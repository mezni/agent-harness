from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ModelRequest:
    system_prompt: str
    user_prompt: str
    model_id: str
    temperature: float
    max_tokens: int


@dataclass(frozen=True)
class ModelResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    provider: str | None = None
    model_id: str | None = None


class ModelClient(Protocol):
    async def complete(
        self,
        request: ModelRequest,
    ) -> ModelResponse:
        ...
