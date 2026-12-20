from agent_harness.core.contracts.model_client import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
)


class FakeLLMProvider:
    @property
    def name(self) -> str:
        return "fake"

    async def complete(
        self,
        request: ModelRequest,
    ) -> ModelResponse:
        return ModelResponse(
            content=(
                "This is a deterministic fake model response. "
                "The LLM Gateway integration is working."
            ),
            usage=ModelUsage(
                input_tokens=100,
                output_tokens=30,
            ),
            provider=self.name,
            model_id=request.model_id,
            finish_reason="stop",
        )
