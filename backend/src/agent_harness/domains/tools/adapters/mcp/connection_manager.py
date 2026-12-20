from __future__ import annotations

import logging
from contextlib import AsyncExitStack

from mcp import Client

from agent_harness.domains.tools.adapters.mcp.config import (
    McpServerConfig,
)
from agent_harness.domains.tools.adapters.mcp.exceptions import (
    McpConnectionError,
)

logger = logging.getLogger(__name__)


class McpConnectionManager:
    def __init__(self) -> None:
        self._stack = AsyncExitStack()
        self._clients: dict[str, Client] = {}
        self._started = False

    async def start(self) -> None:
        if self._started:
            return

        await self._stack.__aenter__()
        self._started = True

    async def connect(
        self,
        config: McpServerConfig,
    ) -> Client:
        if not self._started:
            raise McpConnectionError("MCP connection manager is not started.")

        if not config.enabled:
            raise McpConnectionError("MCP server is disabled.")

        if config.server_id in self._clients:
            return self._clients[config.server_id]

        try:
            client = Client(str(config.endpoint))

            connected_client = await self._stack.enter_async_context(client)

            self._clients[config.server_id] = connected_client

            logger.info(
                "MCP server connected",
                extra={"server_id": config.server_id},
            )

            return connected_client

        except Exception as exc:
            logger.exception(
                "MCP server connection failed",
                extra={"server_id": config.server_id},
            )

            raise McpConnectionError("Unable to connect to the configured MCP server.") from exc

    def get(self, server_id: str) -> Client:
        client = self._clients.get(server_id)

        if client is None:
            raise McpConnectionError("MCP server is not connected.")

        return client

    async def close(self) -> None:
        if not self._started:
            return

        self._clients.clear()
        await self._stack.aclose()
        self._started = False
