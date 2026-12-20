import pytest

from agent_harness.domains.agents.definitions.parser import (
    AgentDefinitionParser,
)


def test_parse_valid_definition() -> None:
    content = """---
id: test-agent
name: Test Agent
version: 1.0.0
---
# Instructions

Review the input.
"""

    parsed = AgentDefinitionParser().parse(content)

    assert parsed.metadata["id"] == "test-agent"
    assert "# Instructions" in parsed.instructions


def test_reject_missing_frontmatter() -> None:
    with pytest.raises(ValueError):
        AgentDefinitionParser().parse("# Agent")
