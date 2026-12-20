from dataclasses import dataclass

from agent_harness.domains.llm_gateway.catalog import ModelCatalog
from agent_harness.domains.llm_gateway.models import ModelDefinition


@dataclass(frozen=True)
class ModelRoutingDecision:
    requested_model_id: str
    selected_model: ModelDefinition
    routing_reason: str


class ModelRouter:
    def __init__(self, catalog: ModelCatalog) -> None:
        self._catalog = catalog

    def resolve(
        self,
        requested_model_id: str,
    ) -> ModelRoutingDecision:
        model = self._catalog.get(requested_model_id)

        return ModelRoutingDecision(
            requested_model_id=requested_model_id,
            selected_model=model,
            routing_reason="EXPLICIT_APPROVED_MODEL",
        )
