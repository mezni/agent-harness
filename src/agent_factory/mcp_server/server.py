"""Serveur MCP utilisé par Copilot dans VS Code."""
import os

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from agent_factory.core import registry, tasks

mcp = FastMCP(
    "agent-factory",
    host=os.getenv("MCP_HOST", "127.0.0.1"),
    port=8001,
    stateless_http=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["localhost:*", "127.0.0.1:*"],
        allowed_origins=["http://localhost:*", "http://127.0.0.1:*"],
    ),
)


@mcp.tool()
def get_agent(name: str = "dev-agent") -> str:
    """Retourne les instructions de l'agent. À appeler avant de commencer."""
    agent = registry.get_agent(name)
    return f"{agent.name} v{agent.version}\n\n{agent.instructions}"


@mcp.tool()
def get_project_standards(name: str = "dev-agent") -> str:
    """Retourne les règles de code du projet."""
    return registry.get_agent(name).standards


@mcp.tool()
def log_run(request: str, summary: str, success: bool, name: str = "dev-agent") -> str:
    """Enregistre le résultat d'une demande traitée dans l'IDE."""
    status = tasks.DONE if success else tasks.FAILED
    return tasks.create(registry.get_agent(name), request[:4000], "vscode", status, summary[:4000])


if __name__ == "__main__":
    tasks.init()
    mcp.run(transport="streamable-http")
