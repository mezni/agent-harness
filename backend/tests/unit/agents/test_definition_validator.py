import pytest

from agent_harness.domains.agents.definitions.validator import (
    AgentDefinitionValidator,
)


def test_validate_agent_definition() -> None:
    content = """---
id: test-agent
name: Test Agent
version: 1.0.0
description: Test definition
category: testing
status: active
model:
  provider: configurable
  model_id: configurable
input_schema:
  type: object
output_schema:
  type: object
---
# Instructions

Perform the test.
"""

    definition, instructions = AgentDefinitionValidator().validate(content)

    assert definition.id == "test-agent"
    assert definition.version == "1.0.0"
    assert "Perform the test." in instructions


def test_reject_invalid_agent_id() -> None:
    content = """---
id: Invalid Agent ID
name: Test Agent
version: 1.0.0
description: Test definition
category: testing
model:
  provider: configurable
  model_id: configurable
input_schema:
  type: object
output_schema:
  type: object
---
Instructions
"""

    with pytest.raises(ValueError):
        AgentDefinitionValidator().validate(content)
