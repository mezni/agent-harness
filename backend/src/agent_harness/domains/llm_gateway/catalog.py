from decimal import Decimal

from agent_harness.domains.llm_gateway.models import (
    ModelCapability,
    ModelDefinition,
    ModelPricing,
)


class ModelCatalog:
    def __init__(self) -> None:
        self._models: dict[str, ModelDefinition] = {}

    def register(self, model: ModelDefinition) -> None:
        if model.id in self._models:
            raise ValueError(f"Duplicate model identifier: {model.id}")

        self._models[model.id] = model

    def get(self, model_id: str) -> ModelDefinition:
        model = self._models.get(model_id)

        if model is None or not model.enabled:
            raise ValueError("Requested model is unavailable.")

        return model

    def list_enabled(self) -> list[ModelDefinition]:
        return [
            model
            for model in self._models.values()
            if model.enabled
        ]


def create_initial_catalog() -> ModelCatalog:
    catalog = ModelCatalog()

    catalog.register(
        ModelDefinition(
            id="example-model",
            provider="fake",
            provider_model_id="fake-model-v1",
            display_name="Example Test Model",
            context_window=32000,
            max_output_tokens=4000,
            capabilities=ModelCapability(
                supports_streaming=True,
                supports_json_output=True,
            ),
            pricing=ModelPricing(
                input_cost_per_million_tokens=Decimal("0"),
                output_cost_per_million_tokens=Decimal("0"),
            ),
        )
    )

    return catalog
