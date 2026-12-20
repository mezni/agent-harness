from __future__ import annotations

import logging
from typing import Any

from mcp.types import Tool

from agent_harness.domains.tools.adapters.mcp.connection_manager import (
    McpConnectionManager,
)
from agent_harness.domains.tools.adapters.mcp.exceptions import (
    McpToolExecutionError,
    McpToolNotFoundError,
    McpToolOutputError,
)
from agent_harness.domains.tools.models import ToolInvocation

logger = logging.getLogger(__name__)


class McpToolAdapter:
    tool_type = "MCP"

    def __init__(
        self,
        *,
        tool_id: str,
        server_id: str,
        mcp_tool_name: str,
        connection_manager: McpConnectionManager,
    ) -> None:
        self._tool_id = tool_id
        self._server_id = server_id
        self._mcp_tool_name = mcp_tool_name
        self._connections = connection_manager

    async def discover(self) -> Tool:
        """Retrieve the configured MCP tool metadata."""

        client = self._connections.get(self._server_id)

        result = await client.list_tools()

        for tool in result.tools:
            if tool.name == self._mcp_tool_name:
                return tool

        raise McpToolNotFoundError("Configured MCP tool was not found on its server.")

    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]:
        if invocation.tool_id != self._tool_id:
            raise McpToolExecutionError("MCP tool identity mismatch.")

        client = self._connections.get(self._server_id)

        try:
            result = await client.call_tool(
                self._mcp_tool_name,
                invocation.arguments,
            )

        except Exception as exc:
            logger.exception(
                "MCP tool invocation failed",
                extra={
                    "tool_id": self._tool_id,
                    "server_id": self._server_id,
                },
            )

            raise McpToolExecutionError("MCP tool invocation failed.") from exc

        if result.is_error:
            raise McpToolExecutionError("MCP server reported a tool execution error.")

        structured_content = result.structured_content

        if not isinstance(structured_content, dict):
            raise McpToolOutputError("MCP tool did not return structured object content.")

        return structured_content

    async def health_check(self) -> bool:
        try:
            await self.discover()
            return True
        except Exception:
            return False
