
from typing import Any, Protocol
from uuid import UUID


class InternalServiceRequest(Protocol):
    """Trusted request context for an internal service operation."""

    @property
    def tenant_id(self) -> UUID: ...

    @property
    def execution_id(self) -> UUID: ...

    @property
    def correlation_id(self) -> str: ...

    @property
    def operation_id(self) -> str: ...

    @property
    def arguments(self) -> dict[str, Any]: ...


class InternalServiceHandler(Protocol):
    """Contract implemented by an approved internal service."""

    async def execute(
        self,
        request: InternalServiceRequest,
    ) -> dict[str, Any]:
        ...


class InternalServiceRegistry(Protocol):
    """Resolves only explicitly registered internal service operations."""

    def get(
        self,
        operation_id: str,
    ) -> InternalServiceHandler:
        ...

