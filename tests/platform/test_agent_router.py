from pathlib import Path

from agent_platform.platform.agent_registry import AgentRegistry
from agent_platform.platform.agent_router import AgentRouter


def create_router(tmp_path: Path) -> AgentRouter:
    catalog = tmp_path / "agents.yaml"

    catalog.write_text(
        """
kind: AgentCatalog
agents:
  - id: python-security-reviewer
    name: Python Security Reviewer
    version: 1.0.0
    capabilities:
      - security-review
    supported_clients:
      - client-alpha
    status: active

  - id: python-architect
    name: Python Architect
    version: 1.0.0
    capabilities:
      - architecture-review
    supported_clients:
      - client-alpha
    status: active

  - id: inactive-security-agent
    name: Inactive Security Agent
    version: 1.0.0
    capabilities:
      - security-review
    supported_clients:
      - client-alpha
    status: inactive

  - id: client-beta-security-agent
    name: Client Beta Security Agent
    version: 1.0.0
    capabilities:
      - security-review
    supported_clients:
      - client-beta
    status: active
""",
        encoding="utf-8",
    )

    registry = AgentRegistry(catalog_path=catalog)
    return AgentRouter(registry)


def test_route_to_matching_agent(tmp_path: Path) -> None:
    router = create_router(tmp_path)

    agent = router.route("client-alpha", "security-review")

    assert agent is not None
    assert agent["id"] == "python-security-reviewer"


def test_route_returns_none_for_unknown_capability(
    tmp_path: Path,
) -> None:
    router = create_router(tmp_path)

    agent = router.route("client-alpha", "unknown-capability")

    assert agent is None


def test_route_returns_none_for_unknown_client(
    tmp_path: Path,
) -> None:
    router = create_router(tmp_path)

    agent = router.route("client-unknown", "security-review")

    assert agent is None


def test_route_excludes_inactive_agents(tmp_path: Path) -> None:
    router = create_router(tmp_path)

    agent = router.route("client-alpha", "security-review")

    assert agent is not None
    assert agent["id"] != "inactive-security-agent"


def test_route_does_not_select_another_clients_agent(
    tmp_path: Path,
) -> None:
    router = create_router(tmp_path)

    agent = router.route("client-alpha", "security-review")

    assert agent is not None
    assert "client-alpha" in agent["supported_clients"]
    assert agent["id"] != "client-beta-security-agent"
