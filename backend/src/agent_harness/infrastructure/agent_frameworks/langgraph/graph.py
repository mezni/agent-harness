from uuid import UUID

from langgraph.graph import END, START, StateGraph

from agent_harness.core.contracts.model_client import (
    ModelClient,
    ModelRequest,
)
from agent_harness.infrastructure.agent_frameworks.langgraph.state import (
    AgentGraphState,
)


def build_agent_graph(
    model_client: ModelClient,
    *,
    tenant_id: UUID | None = None,
    execution_id: UUID | None = None,
    agent_id: str | None = None,
):
    async def invoke_model(
        state: AgentGraphState,
    ) -> dict:
        response = await model_client.complete(
            ModelRequest(
                system_prompt=state["system_prompt"],
                user_prompt=state["user_prompt"],
                model_id=state["model_id"],
                temperature=state["temperature"],
                max_tokens=state["max_tokens"],
                tenant_id=tenant_id,
                execution_id=execution_id,
                agent_id=agent_id,
            )
        )

        return {
            "response": response.content,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }

    builder = StateGraph(AgentGraphState)

    builder.add_node("invoke_model", invoke_model)
    builder.add_edge(START, "invoke_model")
    builder.add_edge("invoke_model", END)

    return builder.compile()
