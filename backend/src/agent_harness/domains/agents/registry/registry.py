from pathlib import Path

from agent_harness.domains.agents.definitions.schema import (
    AgentDefinition,
    AgentStatus,
)
from agent_harness.domains.agents.definitions.validator import (
    AgentDefinitionValidator,
)


class AgentRegistry:
    def __init__(self, definitions_directory: Path) -> None:
        self._definitions_directory = definitions_directory
        self._validator = AgentDefinitionValidator()

        self._definitions: dict[str, AgentDefinition] = {}
        self._instructions: dict[str, str] = {}

    def load(self) -> None:
        if not self._definitions_directory.is_dir():
            raise FileNotFoundError(
                f"Agent definitions directory not found: {self._definitions_directory}"
            )

        definitions: dict[str, AgentDefinition] = {}
        instructions: dict[str, str] = {}

        for path in sorted(self._definitions_directory.rglob("*.md")):
            content = path.read_text(encoding="utf-8")

            definition, instruction_body = self._validator.validate(content)

            if definition.status != AgentStatus.ACTIVE:
                continue

            key = f"{definition.id}:{definition.version}"

            if key in definitions:
                raise ValueError(f"Duplicate agent definition: {key}")

            definitions[key] = definition
            instructions[key] = instruction_body

        self._definitions = definitions
        self._instructions = instructions

    def get(
        self,
        agent_id: str,
        version: str,
    ) -> AgentDefinition:
        key = f"{agent_id}:{version}"

        try:
            return self._definitions[key]
        except KeyError as exc:
            raise LookupError(f"Agent definition not found: {key}") from exc

    def get_instructions(
        self,
        agent_id: str,
        version: str,
    ) -> str:
        key = f"{agent_id}:{version}"

        try:
            return self._instructions[key]
        except KeyError as exc:
            raise LookupError(f"Agent instructions not found: {key}") from exc

    def list_definitions(self) -> tuple[AgentDefinition, ...]:
        return tuple(self._definitions.values())
