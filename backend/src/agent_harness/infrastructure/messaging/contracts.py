from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class MessageEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True)

    message_id: UUID = Field(default_factory=uuid4)
    message_type: str
    schema_version: int = 1

    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    correlation_id: UUID | None = None
    tenant_id: UUID | None = None

    payload: dict[str, Any]
