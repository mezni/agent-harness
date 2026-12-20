from decimal import Decimal

from agent_harness.core.contracts.model_client import ModelUsage
from agent_harness.domains.llm_gateway.models import ModelPricing
from agent_harness.domains.llm_gateway.pricing import (
    calculate_model_cost,
)


def test_calculates_model_cost():
    usage = ModelUsage(
        input_tokens=1000,
        output_tokens=500,
    )

    pricing = ModelPricing(
        input_cost_per_million_tokens=Decimal("2"),
        output_cost_per_million_tokens=Decimal("8"),
    )

    result = calculate_model_cost(usage, pricing)

    assert result == Decimal("0.006")
