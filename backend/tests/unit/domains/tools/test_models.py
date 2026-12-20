from uuid import uuid4

import pytest
from pydantic import ValidationError

from agent_harness.domains.tools.enums import (
    ToolOperationType,
    ToolRiskLevel,
    ToolStatus,
    ToolType,
)
from agent_harness.domains.tools.models import (
    ToolDefinition,
    ToolInvocation,
)


def create_tool_definition(**overrides):
    values = {
        "id": "github.read_repository",
        "name": "Read Repository",
        "version": "1.0.0",
        "description": "Read repository metadata and contents.",
        "tool_type": ToolType.GITHUB,
        "operation_type": ToolOperationType.READ,
        "risk_level": ToolRiskLevel.LOW,
        "status": ToolStatus.ACTIVE,
        "input_schema": {
            "type": "object",
            "properties": {"repository": {"type": "string"}},
            "required": ["repository"],
            "additionalProperties": False,
        },
        "output_schema": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
            "additionalProperties": False,
        },
    }
    values.update(overrides)
    return ToolDefinition(**values)


def test_create_tool_definition():
    definition = create_tool_definition()

    assert definition.id == "github.read_repository"
    assert definition.status == ToolStatus.ACTIVE
    assert definition.tool_type == ToolType.GITHUB


def test_tool_definition_is_immutable():
    definition = create_tool_definition()

    with pytest.raises(ValidationError):
        definition.name = "Modified"


def test_tool_definition_rejects_invalid_version():
    with pytest.raises(ValidationError):
        create_tool_definition(version="invalid")


def test_tool_definition_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        create_tool_definition(unrestricted=True)


def test_create_tool_invocation():
    invocation = ToolInvocation(
        invocation_id=uuid4(),
        execution_id=uuid4(),
        tenant_id=uuid4(),
        agent_id="github-assistant",
        agent_version="1.0.0",
        resource_identifier="example/project",
        tool_id="github.read_repository",
        tool_version="1.0.0",
        arguments={"repository": "example/project"},
        correlation_id="test-correlation",
    )

    assert invocation.tool_id == "github.read_repository"
    assert invocation.agent_id == "github-assistant"
    assert invocation.agent_version == "1.0.0"
    assert invocation.resource_identifier == "example/project"
    assert invocation.arguments["repository"] == "example/project"


def test_tool_invocation_rejects_invalid_identifier():
    with pytest.raises(ValidationError):
        ToolInvocation(
            invocation_id=uuid4(),
            execution_id=uuid4(),
            tenant_id=uuid4(),
            agent_id="github-assistant",
            agent_version="1.0.0",
            tool_id="github.read_repository",
            tool_version="invalid",
            arguments={},
            correlation_id="test-correlation",
        )
