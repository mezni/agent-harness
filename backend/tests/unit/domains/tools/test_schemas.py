import pytest

from agent_harness.domains.tools.exceptions import (
    ToolDefinitionValidationError,
    ToolInputValidationError,
    ToolOutputValidationError,
)
from agent_harness.domains.tools.schemas import (
    validate_json_schema,
    validate_tool_input,
    validate_tool_output,
)

SCHEMA = {
    "type": "object",
    "properties": {
        "repository": {"type": "string"},
    },
    "required": ["repository"],
    "additionalProperties": False,
}


def test_valid_json_schema():
    validate_json_schema(SCHEMA)


def test_invalid_json_schema():
    with pytest.raises(ToolDefinitionValidationError):
        validate_json_schema({"type": "unknown"})


def test_valid_tool_input():
    validate_tool_input(
        SCHEMA,
        {"repository": "example/project"},
    )


def test_invalid_tool_input():
    with pytest.raises(ToolInputValidationError):
        validate_tool_input(
            SCHEMA,
            {"repository": 123},
        )


def test_additional_input_properties_are_rejected():
    with pytest.raises(ToolInputValidationError):
        validate_tool_input(
            SCHEMA,
            {
                "repository": "example/project",
                "admin": True,
            },
        )


def test_invalid_tool_output():
    with pytest.raises(ToolOutputValidationError):
        validate_tool_output(
            SCHEMA,
            {"repository": 123},
        )
