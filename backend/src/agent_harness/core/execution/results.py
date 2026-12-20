from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID


class ExecutionStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"


@dataclass(frozen=True, slots=True)
class AgentExecutionResult:
    execution_id: UUID
    agent_id: str
    agent_version: str

    status: ExecutionStatus

    output: dict[str, Any] | None = None
    error_code: str | None = None
    error_message: str | None = None

    started_at: datetime | None = None
    completed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
