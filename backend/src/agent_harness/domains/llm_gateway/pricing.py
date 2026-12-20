from decimal import Decimal

from agent_harness.core.contracts.model_client import ModelUsage
from agent_harness.domains.llm_gateway.models import ModelPricing


def calculate_model_cost(
    usage: ModelUsage,
    pricing: ModelPricing,
) -> Decimal:
    million = Decimal("1000000")

    regular_input = max(
        0,
        usage.input_tokens - usage.cached_input_tokens,
    )

    input_cost = (
        Decimal(regular_input)
        * pricing.input_cost_per_million_tokens
        / million
    )

    cached_cost = (
        Decimal(usage.cached_input_tokens)
        * pricing.cached_input_cost_per_million_tokens
        / million
    )

    output_cost = (
        Decimal(usage.output_tokens)
        * pricing.output_cost_per_million_tokens
        / million
    )

    return input_cost + cached_cost + output_cost
