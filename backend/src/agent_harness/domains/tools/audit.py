from __future__ import annotations

from datetime import datetime
from typing import Protocol
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ToolExecutionAuditEvent(BaseModel):
    model_config = ConfigDict(frozen=True)

    invocation_id: UUID
    execution_id: UUID
    tenant_id: UUID

    subject_id: str
    tool_id: str
    tool_version: str

    authorization_effect: str
    status: str
    reason_code: str | None = None

    correlation_id: str | None = None
    duration_ms: int | None = Field(default=None, ge=0)

    occurred_at: datetime


class ToolAuditRecorder(Protocol):
    async def record(self, event: ToolExecutionAuditEvent) -> None: ...


class InMemoryToolAuditRecorder:
    """Local implementation for development and unit tests."""

    def __init__(self) -> None:
        self.events: list[ToolExecutionAuditEvent] = []

    async def record(self, event: ToolExecutionAuditEvent) -> None:
        self.events.append(event)
