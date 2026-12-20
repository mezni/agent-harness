from pydantic import ValidationError

from agent_harness.domains.agents.definitions.parser import (
    AgentDefinitionParser,
)
from agent_harness.domains.agents.definitions.schema import AgentDefinition


class AgentDefinitionValidator:
    def __init__(self) -> None:
        self._parser = AgentDefinitionParser()

    def validate(
        self,
        content: str,
    ) -> tuple[AgentDefinition, str]:
        parsed = self._parser.parse(content)

        try:
            definition = AgentDefinition.model_validate(parsed.metadata)
        except ValidationError as exc:
            raise ValueError(f"Invalid agent definition: {exc}") from exc

        return definition, parsed.instructions
