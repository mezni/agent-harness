from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError

from .exceptions import (
    ToolDefinitionValidationError,
    ToolInputValidationError,
    ToolOutputValidationError,
)
from .models import ToolDefinition


def validate_json_schema(
    schema: dict[str, Any],
) -> None:
    """Validate a JSON Schema definition."""

    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        raise ToolDefinitionValidationError(
            "Tool contains an invalid JSON Schema definition."
        ) from exc


def validate_tool_schemas(definition: ToolDefinition) -> None:
    """Validate both JSON Schemas registered with a tool definition."""

    try:
        Draft202012Validator.check_schema(definition.input_schema)
        Draft202012Validator.check_schema(definition.output_schema)
    except SchemaError as exc:
        raise ToolDefinitionValidationError(
            "Tool definition contains an invalid JSON Schema."
        ) from exc


def validate_tool_input(
    schema: dict[str, Any],
    arguments: dict[str, Any],
) -> None:
    """Validate arguments before tool execution."""

    try:
        Draft202012Validator(schema).validate(arguments)
    except ValidationError as exc:
        raise ToolInputValidationError("Tool input does not match the required schema.") from exc


def validate_tool_output(
    schema: dict[str, Any],
    output: dict[str, Any],
) -> None:
    """Validate tool output after execution."""

    try:
        Draft202012Validator(schema).validate(output)
    except ValidationError as exc:
        raise ToolOutputValidationError("Tool output does not match the expected schema.") from exc
