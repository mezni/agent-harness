from unittest.mock import Mock

import pytest

from agent_harness.domains.tools.validation import (
    ToolPayloadValidator,
)


@pytest.fixture
def definition():
    return Mock(
        input_schema={
            "type": "object",
            "properties": {
                "repository": {"type": "string"},
                "branch": {"type": "string"},
            },
            "required": ["repository"],
            "additionalProperties": False,
        },
        output_schema={
            "type": "object",
            "properties": {
                "success": {"type": "boolean"},
            },
            "required": ["success"],
            "additionalProperties": False,
        },
        max_output_bytes=1024,
    )


@pytest.fixture
def validator():
    return ToolPayloadValidator(
        max_input_bytes=1024,
        max_output_bytes=2048,
        max_nesting_depth=5,
    )


def test_valid_input_is_accepted(validator, definition):
    result = validator.validate_input(
        definition,
        {"repository": "example/project"},
    )

    assert result.valid is True


def test_missing_required_input_is_rejected(
    validator,
    definition,
):
    result = validator.validate_input(
        definition,
        {"branch": "main"},
    )

    assert result.valid is False
    assert result.error_code == "SCHEMA_VALIDATION_FAILED"


def test_additional_input_property_is_rejected(
    validator,
    definition,
):
    result = validator.validate_input(
        definition,
        {
            "repository": "example/project",
            "unexpected": "value",
        },
    )

    assert result.valid is False


def test_input_size_limit_is_enforced(
    definition,
):
    validator = ToolPayloadValidator(
        max_input_bytes=20,
    )

    result = validator.validate_input(
        definition,
        {"repository": "a" * 100},
    )

    assert result.valid is False
    assert result.error_code == "PAYLOAD_TOO_LARGE"


def test_output_size_limit_respects_tool_definition(
    validator,
    definition,
):
    result = validator.validate_output(
        definition,
        {"success": True, "extra": "x" * 2000},
    )

    assert result.valid is False
    assert result.error_code == "PAYLOAD_TOO_LARGE"


def test_invalid_output_schema_is_rejected(
    validator,
    definition,
):
    definition.output_schema = {
        "type": "invalid-json-schema-type",
    }

    result = validator.validate_output(
        definition,
        {"success": True},
    )

    assert result.valid is False
    assert result.error_code == "SCHEMA_VALIDATION_ERROR"


def test_non_json_nan_value_is_rejected(
    validator,
    definition,
):
    result = validator.validate_input(
        definition,
        {"repository": float("nan")},
    )

    assert result.valid is False
    assert result.error_code == "INVALID_JSON_VALUE"


def test_nested_payload_limit_is_enforced():
    validator = ToolPayloadValidator(
        max_nesting_depth=2,
    )

    definition = Mock(
        input_schema={"type": "object"},
    )

    result = validator.validate_input(
        definition,
        {"a": {"b": {"c": "too deep"}}},
    )

    assert result.valid is False
    assert result.error_code == "PAYLOAD_TOO_DEEP"


def test_non_object_input_is_rejected(
    validator,
    definition,
):
    result = validator.validate_input(
        definition,
        ["not", "an", "object"],
    )

    assert result.valid is False
    assert result.error_code == "PAYLOAD_MUST_BE_OBJECT"


def test_valid_output_is_accepted(
    validator,
    definition,
):
    result = validator.validate_output(
        definition,
        {"success": True},
    )

    assert result.valid is True
