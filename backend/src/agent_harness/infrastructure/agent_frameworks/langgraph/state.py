from typing import TypedDict


class AgentGraphState(TypedDict):
    system_prompt: str
    user_prompt: str
    model_id: str
    temperature: float
    max_tokens: int
    response: str
    input_tokens: int | None
    output_tokens: int | None
