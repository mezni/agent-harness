from pathlib import Path

import pytest

from agent_harness.domains.agents.registry.registry import AgentRegistry


def test_registry_loads_active_definitions(tmp_path: Path) -> None:
    definition = tmp_path / "test-agent.md"

    definition.write_text(
        """---
id: test-agent
name: Test Agent
version: 1.0.0
description: Test agent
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

Test instructions.
""",
        encoding="utf-8",
    )

    registry = AgentRegistry(tmp_path)
    registry.load()

    loaded = registry.get("test-agent", "1.0.0")

    assert loaded.name == "Test Agent"
    assert "Test instructions." in registry.get_instructions(
        "test-agent",
        "1.0.0",
    )


def test_registry_rejects_missing_directory(tmp_path: Path) -> None:
    registry = AgentRegistry(tmp_path / "missing")

    with pytest.raises(FileNotFoundError):
        registry.load()
