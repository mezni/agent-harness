import pytest

from agent_harness.core.contracts.model_client import (
    ModelRequest,
    ModelResponse,
)
from agent_harness.infrastructure.agent_frameworks.langgraph.graph import (
    build_agent_graph,
)


class FakeModelClient:
    def __init__(self) -> None:
        self.requests: list[ModelRequest] = []

    async def complete(
        self,
        request: ModelRequest,
    ) -> ModelResponse:
        self.requests.append(request)

        return ModelResponse(
            content="Architecture assessment completed.",
            input_tokens=100,
            output_tokens=50,
            provider="fake",
            model_id=request.model_id,
        )


@pytest.mark.asyncio
async def test_graph_invokes_model_client():
    model_client = FakeModelClient()
    graph = build_agent_graph(model_client)

    result = await graph.ainvoke(
        {
            "system_prompt": "You are an architecture advisor.",
            "user_prompt": "Assess this solution.",
            "model_id": "test-model",
            "temperature": 0.2,
            "max_tokens": 1000,
            "response": "",
            "input_tokens": None,
            "output_tokens": None,
        }
    )

    assert result["response"] == "Architecture assessment completed."
    assert result["input_tokens"] == 100
    assert result["output_tokens"] == 50
    assert len(model_client.requests) == 1
