from pathlib import Path

import pytest

from agent_platform.platform.client_context import (
    ClientContextResolver,
)


def create_knowledge_dir(tmp_path: Path) -> Path:
    knowledge_dir = tmp_path / "clients"
    knowledge_dir.mkdir()

    (knowledge_dir / "client-alpha-rules.md").write_text(
        "# Client Alpha Rules\nSynthetic test rules.",
        encoding="utf-8",
    )

    (knowledge_dir / "client-beta-rules.md").write_text(
        "# Client Beta Rules\nDifferent synthetic rules.",
        encoding="utf-8",
    )

    return knowledge_dir


def test_resolve_client_rules(tmp_path: Path) -> None:
    resolver = ClientContextResolver(knowledge_dir=create_knowledge_dir(tmp_path))

    context = resolver.resolve("client-alpha")

    assert context.client_id == "client-alpha"
    assert "Client Alpha Rules" in context.rules


def test_client_id_is_normalized(tmp_path: Path) -> None:
    resolver = ClientContextResolver(knowledge_dir=create_knowledge_dir(tmp_path))

    context = resolver.resolve(" CLIENT-ALPHA ")

    assert context.client_id == "client-alpha"


def test_unknown_client_raises_error(tmp_path: Path) -> None:
    resolver = ClientContextResolver(knowledge_dir=create_knowledge_dir(tmp_path))

    with pytest.raises(FileNotFoundError):
        resolver.resolve("client-unknown")


def test_empty_client_id_raises_error(tmp_path: Path) -> None:
    resolver = ClientContextResolver(knowledge_dir=create_knowledge_dir(tmp_path))

    with pytest.raises(ValueError):
        resolver.resolve("")


def test_empty_knowledge_file_raises_error(
    tmp_path: Path,
) -> None:
    knowledge_dir = tmp_path / "clients"
    knowledge_dir.mkdir()

    (knowledge_dir / "client-empty-rules.md").write_text(
        "",
        encoding="utf-8",
    )

    resolver = ClientContextResolver(knowledge_dir=knowledge_dir)

    with pytest.raises(ValueError):
        resolver.resolve("client-empty")
