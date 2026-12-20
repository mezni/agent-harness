import re
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationInfo,
    field_validator,
)

from .enums import (
    AuthorizationEffect,
    ToolExecutionStatus,
    ToolOperationType,
    ToolRiskLevel,
    ToolStatus,
    ToolType,
)

TOOL_ID_PATTERN = r"^[a-z][a-z0-9_.-]{2,127}$"
SEMVER_PATTERN = r"^\d+\.\d+\.\d+$"


def validate_semver(value: str) -> str:
    if re.fullmatch(SEMVER_PATTERN, value) is None:
        raise ValueError("Version must use semantic versioning (major.minor.patch).")

    major, minor, patch = value.split(".")

    if any(len(part) > 1 and part.startswith("0") for part in (major, minor, patch)):
        raise ValueError("Version must use canonical SemVer numbers.")

    return value


class ToolDefinition(BaseModel):
    """Platform-managed definition of an available tool."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    id: str = Field(pattern=TOOL_ID_PATTERN)
    name: str = Field(min_length=2, max_length=150)
    version: str = Field(pattern=SEMVER_PATTERN)
    description: str = Field(
        min_length=10,
        max_length=2000,
    )

    tool_type: ToolType
    operation_type: ToolOperationType
    risk_level: ToolRiskLevel

    status: ToolStatus = ToolStatus.DRAFT

    input_schema: dict[str, Any]
    output_schema: dict[str, Any]

    requires_approval: bool = False

    timeout_seconds: int = Field(
        default=30,
        ge=1,
        le=300,
    )

    max_output_bytes: int = Field(
        default=1_048_576,
        ge=1,
        le=10_485_760,
    )

    @field_validator("version")
    @classmethod
    def validate_version(cls, value: str) -> str:
        return validate_semver(value)

    @field_validator("timeout_seconds", "max_output_bytes")
    @classmethod
    def validate_positive_limits(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Tool limits must be positive.")
        return value

    @field_validator("input_schema", "output_schema")
    @classmethod
    def validate_schema_object(cls, value: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(value, dict):
            raise ValueError("Tool schemas must be JSON objects.")
        return value


class ToolInvocation(BaseModel):
    """A request to execute a registered tool."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    invocation_id: UUID
    execution_id: UUID
    tenant_id: UUID

    agent_id: str = Field(
        min_length=3,
        max_length=128,
    )
    agent_version: str = Field(pattern=SEMVER_PATTERN)
    resource_identifier: str | None = Field(
        default=None,
        max_length=512,
    )

    tool_id: str = Field(pattern=TOOL_ID_PATTERN)
    tool_version: str = Field(pattern=SEMVER_PATTERN)

    arguments: dict[str, Any]

    correlation_id: str = Field(
        min_length=1,
        max_length=128,
    )

    requested_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("tool_version")
    @classmethod
    def validate_tool_version(cls, value: str) -> str:
        return validate_semver(value)

    @field_validator("agent_version")
    @classmethod
    def validate_agent_version(cls, value: str) -> str:
        return validate_semver(value)


class ToolAuthorizationDecision(BaseModel):
    """Result of an independent platform authorization evaluation."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    effect: AuthorizationEffect

    policy_id: str | None = None
    policy_version: str | None = None

    reason_code: str = Field(
        min_length=1,
        max_length=100,
    )

    reason: str = Field(
        min_length=1,
        max_length=1000,
    )

    approval_reference: UUID | None = None

    evaluated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ToolExecutionResult(BaseModel):
    """Normalized result returned by the tool execution boundary."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    invocation_id: UUID
    execution_id: UUID

    tool_id: str = Field(pattern=TOOL_ID_PATTERN)
    tool_version: str = Field(pattern=SEMVER_PATTERN)

    status: ToolExecutionStatus

    output: dict[str, Any] | None = None

    error_code: str | None = None
    message: str | None = None

    started_at: datetime
    completed_at: datetime

    duration_ms: int = Field(ge=0)

    @field_validator("tool_version")
    @classmethod
    def validate_tool_version(cls, value: str) -> str:
        return validate_semver(value)

    @field_validator("completed_at")
    @classmethod
    def validate_completion_time(
        cls,
        value: datetime,
        info: ValidationInfo,
    ) -> datetime:
        started_at = info.data.get("started_at")
        if started_at and value < started_at:
            raise ValueError("completed_at cannot be earlier than started_at")
        return value
