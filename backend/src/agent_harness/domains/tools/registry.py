
from collections.abc import Sequence
from threading import RLock
from uuid import UUID

from .contracts import ToolRegistry
from .enums import ToolStatus
from .exceptions import (
    ToolAlreadyRegisteredError,
    ToolNotFoundError,
    ToolRegistryConflictError,
)
from .models import ToolDefinition
from .schemas import validate_json_schema


class InMemoryToolRegistry(ToolRegistry):
    """
    Thread-safe, in-memory implementation of ToolRegistry.

    Registry keys are based on tool ID and version.
    Authorization is intentionally outside this component.
    """

    def __init__(self) -> None:
        self._definitions: dict[
            tuple[str, str], ToolDefinition
        ] = {}
        self._lock = RLock()

    async def register(
        self,
        definition: ToolDefinition,
    ) -> None:
        """Register a new tool definition."""

        validate_json_schema(definition.input_schema)
        validate_json_schema(definition.output_schema)

        key = (definition.id, definition.version)

        with self._lock:
            if key in self._definitions:
                raise ToolAlreadyRegisteredError(
                    f"Tool '{definition.id}' version "
                    f"'{definition.version}' is already registered."
                )

            self._definitions[key] = definition

    async def get(
        self,
        tool_id: str,
        version: str,
    ) -> ToolDefinition:
        """Retrieve an exact tool version."""

        with self._lock:
            definition = self._definitions.get(
                (tool_id, version)
            )

        if definition is None:
            raise ToolNotFoundError(
                f"Tool '{tool_id}' version '{version}' was not found."
            )

        return definition

    async def list_active(
        self,
        tenant_id: UUID | None = None,
    ) -> Sequence[ToolDefinition]:
        """
        List globally active definitions.

        Tenant-specific visibility and authorization are not
        implemented by this registry.
        """

        with self._lock:
            return tuple(
                definition
                for definition in self._definitions.values()
                if definition.status == ToolStatus.ACTIVE
            )

    async def list_versions(
        self,
        tool_id: str,
    ) -> Sequence[ToolDefinition]:
        """List all registered versions of a tool."""

        with self._lock:
            versions = tuple(
                definition
                for (registered_id, _), definition
                in self._definitions.items()
                if registered_id == tool_id
            )

        if not versions:
            raise ToolNotFoundError(
                f"Tool '{tool_id}' was not found."
            )

        return tuple(
            sorted(
                versions,
                key=lambda item: tuple(
                    int(part)
                    for part in item.version.split(".")
                ),
            )
        )

    async def update_status(
        self,
        tool_id: str,
        version: str,
        status: ToolStatus,
    ) -> ToolDefinition:
        """Replace the immutable definition with a new status."""

        key = (tool_id, version)

        with self._lock:
            current = self._definitions.get(key)

            if current is None:
                raise ToolNotFoundError(
                    f"Tool '{tool_id}' version '{version}' was not found."
                )

            if current.status == ToolStatus.DISABLED:
                if status == ToolStatus.ACTIVE:
                    raise ToolRegistryConflictError(
                        "Disabled tools cannot be reactivated."
                    )

            updated = current.model_copy(
                update={"status": status}
            )

            self._definitions[key] = updated

            return updated

