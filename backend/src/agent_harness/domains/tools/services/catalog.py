
from collections.abc import Sequence

from agent_harness.domains.tools.contracts import ToolRegistry
from agent_harness.domains.tools.enums import ToolStatus
from agent_harness.domains.tools.exceptions import (
    ToolDefinitionValidationError,
)
from agent_harness.domains.tools.models import ToolDefinition


class ToolCatalogService:
    """Application service for tool catalog management."""

    def __init__(
        self,
        registry: ToolRegistry,
    ) -> None:
        self._registry = registry

    async def register_tool(
        self,
        definition: ToolDefinition,
    ) -> None:
        if definition.status != ToolStatus.DRAFT:
            raise ToolDefinitionValidationError(
                "New tool definitions must initially be registered as DRAFT."
            )

        await self._registry.register(definition)

    async def get_tool(
        self,
        tool_id: str,
        version: str,
    ) -> ToolDefinition:
        return await self._registry.get(
            tool_id,
            version,
        )

    async def list_available_tools(
        self,
    ) -> Sequence[ToolDefinition]:
        return await self._registry.list_active()

    async def list_versions(
        self,
        tool_id: str,
    ) -> Sequence[ToolDefinition]:
        return await self._registry.list_versions(tool_id)

    async def activate_tool(
        self,
        tool_id: str,
        version: str,
    ) -> ToolDefinition:
        definition = await self._registry.get(
            tool_id,
            version,
        )

        if definition.status not in (
            ToolStatus.DRAFT,
            ToolStatus.DEPRECATED,
        ):
            raise ToolDefinitionValidationError(
                "Only draft or deprecated tools can be activated."
            )

        return await self._registry.update_status(
            tool_id,
            version,
            ToolStatus.ACTIVE,
        )

    async def disable_tool(
        self,
        tool_id: str,
        version: str,
    ) -> ToolDefinition:
        return await self._registry.update_status(
            tool_id,
            version,
            ToolStatus.DISABLED,
        )

    async def deprecate_tool(
        self,
        tool_id: str,
        version: str,
    ) -> ToolDefinition:
        return await self._registry.update_status(
            tool_id,
            version,
            ToolStatus.DEPRECATED,
        )

