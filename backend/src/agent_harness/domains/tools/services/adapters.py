from __future__ import annotations

from threading import RLock

from agent_harness.domains.tools.contracts import ToolAdapter
from agent_harness.domains.tools.exceptions import ToolRegistryConflictError


class InMemoryToolAdapterRegistry:
    """Resolves adapters by trusted tool type."""

    def __init__(self) -> None:
        self._adapters: dict[str, ToolAdapter] = {}
        self._lock = RLock()

    def register(
        self,
        *,
        tool_id: str,
        tool_type: str,
        adapter: ToolAdapter,
    ) -> None:
        if not tool_type:
            raise ValueError("Adapter tool_type cannot be empty.")

        with self._lock:
            if tool_type in self._adapters:
                raise ToolRegistryConflictError(
                    f"An adapter is already registered for {tool_type}."
                )

            self._adapters[tool_type] = adapter

    def get(
        self,
        *,
        tool_id: str,
        tool_type: str,
    ) -> ToolAdapter:
        with self._lock:
            adapter = self._adapters.get(tool_type)

        if adapter is None:
            raise ToolRegistryConflictError(f"No adapter is registered for tool type {tool_type}.")

        return adapter
