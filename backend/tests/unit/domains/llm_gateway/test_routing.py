from decimal import Decimal

import pytest

from agent_harness.domains.llm_gateway.catalog import ModelCatalog
from agent_harness.domains.llm_gateway.models import (
    ModelCapability,
    ModelDefinition,
    ModelPricing,
)
from agent_harness.domains.llm_gateway.routing import ModelRouter


def make_model(model_id: str = "approved-model", *, enabled: bool = True) -> ModelDefinition:
    return ModelDefinition(
        id=model_id,
        provider="fake",
        provider_model_id=f"{model_id}-provider",
        display_name="Approved Model",
        context_window=32_000,
        max_output_tokens=4_000,
        capabilities=ModelCapability(),
        pricing=ModelPricing(
            input_cost_per_million_tokens=Decimal("0"),
            output_cost_per_million_tokens=Decimal("0"),
        ),
        enabled=enabled,
    )


def test_enabled_model_can_be_resolved() -> None:
    catalog = ModelCatalog()
    model = make_model()
    catalog.register(model)

    decision = ModelRouter(catalog).resolve(model.id)

    assert decision.requested_model_id == model.id
    assert decision.selected_model == model
    assert decision.routing_reason == "EXPLICIT_APPROVED_MODEL"


def test_unknown_model_is_rejected() -> None:
    router = ModelRouter(ModelCatalog())

    with pytest.raises(ValueError, match="unavailable"):
        router.resolve("unknown-model")


def test_disabled_model_is_rejected() -> None:
    catalog = ModelCatalog()
    catalog.register(make_model(enabled=False))

    with pytest.raises(ValueError, match="unavailable"):
        ModelRouter(catalog).resolve("approved-model")


def test_duplicate_model_identifiers_cannot_be_registered() -> None:
    catalog = ModelCatalog()
    catalog.register(make_model())

    with pytest.raises(ValueError, match="Duplicate model identifier"):
        catalog.register(make_model())
