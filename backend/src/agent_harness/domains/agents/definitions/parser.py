from dataclasses import dataclass
from typing import Any

import yaml


@dataclass(frozen=True, slots=True)
class ParsedAgentDefinition:
    metadata: dict[str, Any]
    instructions: str


class AgentDefinitionParser:
    FRONTMATTER_DELIMITER = "---"

    def parse(self, content: str) -> ParsedAgentDefinition:
        normalized = content.lstrip("\ufeff").strip()

        if not normalized.startswith(self.FRONTMATTER_DELIMITER):
            raise ValueError("Agent definition must start with YAML frontmatter")

        parts = normalized.split(self.FRONTMATTER_DELIMITER, 2)

        if len(parts) != 3 or parts[0].strip():
            raise ValueError("Invalid YAML frontmatter structure")

        metadata = yaml.safe_load(parts[1])

        if not isinstance(metadata, dict):
            raise ValueError("Agent metadata must be a YAML object")

        instructions = parts[2].strip()

        if not instructions:
            raise ValueError("Agent instructions cannot be empty")

        return ParsedAgentDefinition(
            metadata=metadata,
            instructions=instructions,
        )
