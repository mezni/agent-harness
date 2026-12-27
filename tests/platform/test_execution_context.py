from pathlib import Path

import pytest

from agent_platform.platform.agent_registry import AgentRegistry
from agent_platform.platform.agent_router import AgentRouter
from agent_platform.platform.client_context import (
    ClientContextResolver,
)
from agent_platform.platform.execution_context import (
    AgentExecutionContextBuilder,
)


def create_builder(tmp_path: Path) -> AgentExecutionContextBuilder:
    catalog_file = tmp_path / "agents.yaml"

    catalog_file.write_text(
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
""",
        encoding="utf-8",
    )

    knowledge_dir = tmp_path / "clients"
    knowledge_dir.mkdir()

    (knowledge_dir / "client-alpha-rules.md").write_text(
        "# Client Alpha Rules\nSynthetic test rules.",
        encoding="utf-8",
    )

    registry = AgentRegistry(catalog_path=catalog_file)
    router = AgentRouter(registry)

    resolver = ClientContextResolver(knowledge_dir=knowledge_dir)

    return AgentExecutionContextBuilder(
        router=router,
        client_context_resolver=resolver,
    )


def test_build_execution_context(tmp_path: Path) -> None:
    builder = create_builder(tmp_path)

    context = builder.build(
        client_id="client-alpha",
        capability="security-review",
    )

    assert context.client_id == "client-alpha"
    assert context.agent["id"] == "python-security-reviewer"
    assert context.client_context.client_id == "client-alpha"
    assert "Client Alpha Rules" in context.client_context.rules


def test_build_context_with_normalized_client_id(
    tmp_path: Path,
) -> None:
    builder = create_builder(tmp_path)

    context = builder.build(
        client_id=" CLIENT-ALPHA ",
        capability="security-review",
    )

    assert context.client_id == "client-alpha"


def test_build_context_without_matching_agent(
    tmp_path: Path,
) -> None:
    builder = create_builder(tmp_path)

    with pytest.raises(LookupError):
        builder.build(
            client_id="client-alpha",
            capability="unknown-capability",
        )


def test_build_context_for_unknown_client(
    tmp_path: Path,
) -> None:
    builder = create_builder(tmp_path)

    with pytest.raises(FileNotFoundError):
        builder.build(
            client_id="client-unknown",
            capability="security-review",
        )
