from dataclasses import dataclass
from uuid import UUID

from .enums import ToolOperationType, ToolRiskLevel


@dataclass(frozen=True)
class ToolPermission:
    """
    Platform-managed authorization grant.

    This permission must originate from trusted platform
    administration or policy storage.
    """

    permission_id: UUID

    tenant_id: UUID

    subject_id: str

    tool_id: str

    allowed_operations: frozenset[ToolOperationType]

    allowed_action_names: frozenset[str] = frozenset()

    agent_id: str | None = None

    resource_scope: str | None = None

    max_calls_per_execution: int | None = None

    enabled: bool = True


@dataclass(frozen=True)
class ToolPolicyContext:
    """Trusted attributes supplied to a policy evaluation."""

    tenant_id: UUID
    subject_id: str

    agent_id: str
    agent_version: str

    execution_id: UUID

    tool_id: str
    tool_version: str

    operation_type: ToolOperationType
    risk_level: ToolRiskLevel

    resource_identifier: str | None = None
