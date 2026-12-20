from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from jsonschema import (
    Draft202012Validator,
    FormatChecker,
)
from jsonschema.exceptions import SchemaError, UnknownType

from agent_harness.domains.tools.models import ToolDefinition


@dataclass(frozen=True)
class PayloadValidationResult:
    valid: bool
    error_code: str | None = None
    message: str | None = None
    payload_size_bytes: int = 0


class ToolPayloadValidator:
    """
    Validates tool payloads against registered JSON Schemas.

    Validation errors returned to callers are deliberately generic.
    Detailed schema paths and rejected values are not exposed to agents.
    """

    def __init__(
        self,
        *,
        max_input_bytes: int = 256 * 1024,
        max_output_bytes: int = 1024 * 1024,
        max_nesting_depth: int = 32,
        max_validation_errors: int = 10,
    ) -> None:
        if (
            min(
                max_input_bytes,
                max_output_bytes,
                max_nesting_depth,
                max_validation_errors,
            )
            <= 0
        ):
            raise ValueError("Validation limits must be positive.")

        self._max_input_bytes = max_input_bytes
        self._max_output_bytes = max_output_bytes
        self._max_nesting_depth = max_nesting_depth
        self._max_validation_errors = max_validation_errors

    def validate_input(
        self,
        definition: ToolDefinition,
        payload: dict[str, Any],
    ) -> PayloadValidationResult:
        return self._validate(
            schema=definition.input_schema,
            payload=payload,
            max_bytes=self._max_input_bytes,
            payload_name="input",
        )

    def validate_output(
        self,
        definition: ToolDefinition,
        payload: dict[str, Any],
    ) -> PayloadValidationResult:
        return self._validate(
            schema=definition.output_schema,
            payload=payload,
            max_bytes=min(
                self._max_output_bytes,
                definition.max_output_bytes,
            ),
            payload_name="output",
        )

    def _validate(
        self,
        *,
        schema: dict[str, Any],
        payload: dict[str, Any],
        max_bytes: int,
        payload_name: str,
    ) -> PayloadValidationResult:
        if not isinstance(payload, dict):
            return PayloadValidationResult(
                valid=False,
                error_code="PAYLOAD_MUST_BE_OBJECT",
                message=f"Tool {payload_name} must be a JSON object.",
            )

        try:
            serialized = json.dumps(
                payload,
                ensure_ascii=False,
                allow_nan=False,
                separators=(",", ":"),
            ).encode("utf-8")
        except (TypeError, ValueError, OverflowError, RecursionError):
            return PayloadValidationResult(
                valid=False,
                error_code="INVALID_JSON_VALUE",
                message=f"Tool {payload_name} contains unsupported values.",
            )

        payload_size = len(serialized)

        if payload_size > max_bytes:
            return PayloadValidationResult(
                valid=False,
                error_code="PAYLOAD_TOO_LARGE",
                message=f"Tool {payload_name} exceeds the permitted size.",
                payload_size_bytes=payload_size,
            )

        try:
            if self._exceeds_depth(payload, self._max_nesting_depth):
                return PayloadValidationResult(
                    valid=False,
                    error_code="PAYLOAD_TOO_DEEP",
                    message=f"Tool {payload_name} exceeds the nesting limit.",
                    payload_size_bytes=payload_size,
                )

            validator = Draft202012Validator(
                schema,
                format_checker=FormatChecker(),
            )

            errors = list(validator.iter_errors(payload))[: self._max_validation_errors]

            if errors:
                return PayloadValidationResult(
                    valid=False,
                    error_code="SCHEMA_VALIDATION_FAILED",
                    message=f"Tool {payload_name} does not match its schema.",
                    payload_size_bytes=payload_size,
                )

        except (SchemaError, TypeError, ValueError, RecursionError, UnknownType):
            return PayloadValidationResult(
                valid=False,
                error_code="SCHEMA_VALIDATION_ERROR",
                message="The registered tool schema could not be evaluated.",
                payload_size_bytes=payload_size,
            )

        return PayloadValidationResult(
            valid=True,
            payload_size_bytes=payload_size,
        )

    @staticmethod
    def _exceeds_depth(
        value: Any,
        max_depth: int,
        current_depth: int = 0,
    ) -> bool:
        if current_depth > max_depth:
            return True

        if isinstance(value, dict):
            return any(
                ToolPayloadValidator._exceeds_depth(
                    child,
                    max_depth,
                    current_depth + 1,
                )
                for child in value.values()
            )

        if isinstance(value, list):
            return any(
                ToolPayloadValidator._exceeds_depth(
                    child,
                    max_depth,
                    current_depth + 1,
                )
                for child in value
            )

        return False
