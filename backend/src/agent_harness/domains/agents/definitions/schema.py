from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    DISABLED = "disabled"


class AgentModelConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: str = Field(min_length=1, max_length=100)
    model_id: str = Field(min_length=1, max_length=150)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


class AgentLimits(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    max_iterations: int = Field(default=10, ge=1, le=100)
    max_execution_seconds: int = Field(default=300, ge=1, le=3600)
    max_tokens: int = Field(default=12000, ge=1, le=200000)


class AgentDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=1, max_length=150)
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    description: str = Field(min_length=1, max_length=1000)
    category: str = Field(min_length=1, max_length=100)

    status: AgentStatus = AgentStatus.DRAFT

    model: AgentModelConfig
    capabilities: tuple[str, ...] = ()
    tools: tuple[str, ...] = ()

    limits: AgentLimits = Field(default_factory=AgentLimits)

    input_schema: dict[str, Any]
    output_schema: dict[str, Any]

    @field_validator("capabilities", "tools")
    @classmethod
    def validate_unique_values(
        cls,
        values: tuple[str, ...],
    ) -> tuple[str, ...]:
        if len(values) != len(set(values)):
            raise ValueError("Values must be unique")

        return values
