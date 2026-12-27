from pathlib import Path
import sys

# Add project root to path so `app.*` imports work regardless of CWD
# __file__ is tests/platform/test_agent_registry.py, so parent.parent.parent = project root
_project_root = str(Path(__file__).resolve().parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from agent_platform.platform.agent_registry import AgentRegistry


def create_registry(tmp_path: Path) -> AgentRegistry:
    catalog = tmp_path / "agents.yaml"
    catalog.write_text(
        """
kind: AgentCatalog
agents:
  - id: python-architect
    name: Python Architect
    capabilities:
      - architecture-review
    supported_clients:
      - client-alpha
    status: active

  - id: python-security-reviewer
    name: Python Security Reviewer
    capabilities:
      - security-review
    supported_clients:
      - client-alpha
    status: inactive
""",
        encoding="utf-8",
    )

    return AgentRegistry(catalog_path=catalog)


def test_list_agents(tmp_path: Path) -> None:
    registry = create_registry(tmp_path)

    assert len(registry.list_agents()) == 2


def test_get_existing_agent(tmp_path: Path) -> None:
    registry = create_registry(tmp_path)

    agent = registry.get_agent("python-architect")

    assert agent is not None
    assert agent["name"] == "Python Architect"


def test_get_non_existing_agent(tmp_path: Path) -> None:
    registry = create_registry(tmp_path)

    assert registry.get_agent("unknown-agent") is None


def test_find_by_capability(tmp_path: Path) -> None:
    registry = create_registry(tmp_path)

    agents = registry.find_by_capability("security-review")

    assert len(agents) == 1
    assert agents[0]["id"] == "python-security-reviewer"


def test_find_by_client(tmp_path: Path) -> None:
    registry = create_registry(tmp_path)

    agents = registry.find_by_client("client-alpha")

    assert len(agents) == 2


def test_list_active_agents(tmp_path: Path) -> None:
    registry = create_registry(tmp_path)

    agents = registry.list_active_agents()

    assert len(agents) == 1
    assert agents[0]["id"] == "python-architect"
