from dataclasses import dataclass, field
from typing import Literal, Protocol
from uuid import UUID


@dataclass(frozen=True)
class ModelRequest:
    system_prompt: str
    user_prompt: str
    model_id: str
    temperature: float = 0.2
    max_tokens: int = 2000

    # Trusted execution metadata
    tenant_id: UUID | None = None
    execution_id: UUID | None = None
    agent_id: str | None = None

    # Optional structured-output contract
    response_format: Literal["text", "json"] = "text"
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ModelUsage:
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0


@dataclass(frozen=True)
class ModelResponse:
    content: str
    usage: ModelUsage = field(default_factory=ModelUsage)
    provider: str | None = None
    model_id: str | None = None
    finish_reason: str | None = None


class ModelClient(Protocol):
    async def complete(
        self,
        request: ModelRequest,
    ) -> ModelResponse:
        ...
