from __future__ import annotations

from threading import RLock

from agent_harness.domains.tools.contracts import ToolAdapter
from agent_harness.domains.tools.exceptions import (
    ToolRegistryConflictError,
)


class InMemoryToolAdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[
            tuple[str, str],
            ToolAdapter,
        ] = {}
        self._lock = RLock()

    def register(
        self,
        *,
        tool_id: str,
        tool_type: str,
        adapter: ToolAdapter,
    ) -> None:
        if not tool_id or not tool_type:
            raise ValueError("Tool identity cannot be empty.")

        if adapter.tool_type != tool_type:
            raise ValueError("Adapter type does not match registration.")

        key = (tool_id, tool_type)

        with self._lock:
            if key in self._adapters:
                raise ToolRegistryConflictError("An adapter is already registered for this tool.")

            self._adapters[key] = adapter

    def get(
        self,
        *,
        tool_id: str,
        tool_type: str,
    ) -> ToolAdapter:
        with self._lock:
            adapter = self._adapters.get((tool_id, tool_type))

        if adapter is None:
            raise ToolRegistryConflictError("No adapter is registered for this tool.")

        return adapter
