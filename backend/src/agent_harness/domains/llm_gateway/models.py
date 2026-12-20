from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ModelPricing:
    input_cost_per_million_tokens: Decimal
    output_cost_per_million_tokens: Decimal
    cached_input_cost_per_million_tokens: Decimal = Decimal("0")


@dataclass(frozen=True)
class ModelCapability:
    supports_streaming: bool = False
    supports_json_output: bool = False
    supports_tools: bool = False
    supports_vision: bool = False


@dataclass(frozen=True)
class ModelDefinition:
    id: str
    provider: str
    provider_model_id: str
    display_name: str
    context_window: int
    max_output_tokens: int
    capabilities: ModelCapability
    pricing: ModelPricing
    enabled: bool = True
