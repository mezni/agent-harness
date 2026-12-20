from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ModelAccessContext:
    tenant_id: UUID
    agent_id: str
    model_id: str


class ModelAccessPolicy:
    def __init__(
        self,
        allowed_models_by_tenant: dict[UUID, frozenset[str]],
    ) -> None:
        self._allowed_models = allowed_models_by_tenant

    def authorize(
        self,
        context: ModelAccessContext,
    ) -> None:
        allowed = self._allowed_models.get(context.tenant_id, frozenset())

        if context.model_id not in allowed:
            raise PermissionError("Model access is not authorized.")
