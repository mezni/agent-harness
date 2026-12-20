from collections.abc import Sequence
from typing import Any, Protocol
from uuid import UUID

from .enums import ToolStatus
from .models import (
    ToolAuthorizationDecision,
    ToolDefinition,
    ToolExecutionResult,
    ToolInvocation,
)
from .policies import ToolPermission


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

    async def list_versions(
        self,
        tool_id: str,
    ) -> Sequence[ToolDefinition]: ...

    async def update_status(
        self,
        tool_id: str,
        version: str,
        status: ToolStatus,
    ) -> ToolDefinition: ...


class ToolPermissionRepository(Protocol):
    """Provides platform-managed permission grants."""

    async def find_permissions(
        self,
        *,
        tenant_id: UUID,
        subject_id: str,
        tool_id: str,
        agent_id: str,
    ) -> Sequence[ToolPermission]: ...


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

    tool_type: str

    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]: ...

    async def health_check(self) -> bool: ...


class ToolAdapterRegistry(Protocol):
    """Contract for resolving technology-specific tool adapters."""

    def register(
        self,
        *,
        tool_id: str,
        tool_type: str,
        adapter: ToolAdapter,
    ) -> None: ...

    def get(
        self,
        *,
        tool_id: str,
        tool_type: str,
    ) -> ToolAdapter: ...


class McpCredentialResolver(Protocol):
    """Resolves OAuth 2.1 access tokens for MCP server connections.

    The production implementation must:
    - Retrieve credentials from the approved secrets manager.
    - Enforce tenant and subject boundaries.
    - Support token expiration and refresh.
    - Never expose tokens to the agent.
    - Never log authorization headers.
    - Avoid sharing user-specific credentials between tenants.
    """

    async def resolve_access_token(
        self,
        *,
        server_id: str,
        tenant_id: str,
        subject_id: str,
    ) -> str: ...


class ToolExecutionGateway(Protocol):
    """Central boundary for all tool invocations."""

    async def execute(
        self,
        *,
        identity: ToolIdentity,
        invocation: ToolInvocation,
    ) -> ToolExecutionResult: ...
