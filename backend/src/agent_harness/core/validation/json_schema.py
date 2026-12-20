from typing import Any

from jsonschema import Draft202012Validator


def validate_json_schema(
    value: Any,
    schema: dict[str, Any],
) -> None:
    validator = Draft202012Validator(schema)
    validator.validate(value)
