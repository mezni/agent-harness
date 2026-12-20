from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class McpServerConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    server_id: str = Field(min_length=1, max_length=128)
    endpoint: HttpUrl

    enabled: bool = True

    connect_timeout_seconds: float = Field(default=10, gt=0)
    operation_timeout_seconds: float = Field(default=30, gt=0)

    max_event_bytes: int = Field(
        default=1024 * 1024,
        gt=0,
    )

    credential_reference: str | None = None
