from collections.abc import Sequence
from typing import Any, Protocol
from uuid import UUID

from .models import (
    ToolAuthorizationDecision,
    ToolDefinition,
    ToolExecutionResult,
    ToolInvocation,
)


class ToolIdentity(Protocol):
    """Trusted identity attributes required by tool authorization."""

    @property
    def subject_id(self) -> str: ...

    @property
    def tenant_id(self) -> UUID: ...


class ToolRegistry(Protocol):
    """Contract for platform-managed tool discovery."""

    async def register(
        self,
        definition: ToolDefinition,
    ) -> None: ...

    async def get(
        self,
        tool_id: str,
        version: str,
    ) -> ToolDefinition: ...

    async def list_active(
        self,
        tenant_id: UUID | None = None,
    ) -> Sequence[ToolDefinition]: ...


class ToolAuthorizationService(Protocol):
    """Independent authorization service for tool operations."""

    async def authorize(
        self,
        *,
        identity: ToolIdentity,
        invocation: ToolInvocation,
        definition: ToolDefinition,
    ) -> ToolAuthorizationDecision: ...


class ToolAdapter(Protocol):
    """Contract implemented by technology-specific tool adapters."""

    @property
    def tool_type(self) -> str: ...

    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]: ...

    async def health_check(self) -> bool: ...


class ToolExecutionGateway(Protocol):
    """Central boundary for all tool invocations."""

    async def execute(
        self,
        *,
        identity: ToolIdentity,
        invocation: ToolInvocation,
    ) -> ToolExecutionResult: ...
