from agent_harness.infrastructure.agent_frameworks.langgraph.adapter import (
    LangGraphAdapter,
)


class FakeModelClient:
    async def complete(self, request):
        raise NotImplementedError


def test_adapter_creates_executor():
    adapter = LangGraphAdapter(FakeModelClient())

    executor = adapter.create_executor()

    assert adapter.name == "langgraph"
    assert executor is not None
    assert callable(executor.execute)
    assert callable(executor.cancel)
