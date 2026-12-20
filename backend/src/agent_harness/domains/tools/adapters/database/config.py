
from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class DatabaseOperationMode(StrEnum):
    READ_ONLY = "READ_ONLY"
    READ_WRITE = "READ_WRITE"


class DatabaseToolConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    tool_id: str = Field(min_length=1, max_length=128)
    database_id: str = Field(min_length=1, max_length=128)

    operation_mode: DatabaseOperationMode

    query_timeout_seconds: float = Field(
        default=10,
        gt=0,
        le=120,
    )

    max_rows: int = Field(
        default=500,
        gt=0,
        le=10_000,
    )

    max_result_bytes: int = Field(
        default=512 * 1024,
        gt=0,
        le=10 * 1024 * 1024,
    )

    require_tenant_context: bool = True

