class McpAdapterError(Exception):
    """Base exception for MCP adapter failures."""


class McpConnectionError(McpAdapterError):
    pass


class McpToolNotFoundError(McpAdapterError):
    pass


class McpToolExecutionError(McpAdapterError):
    pass


class McpToolOutputError(McpAdapterError):
    pass
