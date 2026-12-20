from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol


class CredentialResolver(Protocol):
    async def resolve_headers(
        self,
        *,
        tool_id: str,
    ) -> Mapping[str, str]: ...


class NoCredentialResolver:
    """Useful for public APIs and local tests."""

    async def resolve_headers(
        self,
        *,
        tool_id: str,
    ) -> Mapping[str, str]:
        return {}
