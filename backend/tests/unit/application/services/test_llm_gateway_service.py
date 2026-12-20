from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from agent_harness.application.services.llm_gateway_service import (
    LLMGatewayService,
)
from agent_harness.core.contracts.model_client import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
)
from agent_harness.domains.llm_gateway.catalog import ModelCatalog
from agent_harness.domains.llm_gateway.models import (
    ModelCapability,
    ModelDefinition,
    ModelPricing,
)
from agent_harness.domains.llm_gateway.policies import ModelAccessPolicy
from agent_harness.domains.llm_gateway.routing import ModelRouter


class FakeProvider:
    def __init__(
        self,
        *,
        name: str = "fake",
        response: ModelResponse | None = None,
    ) -> None:
        self.name = name
        self.calls: list[ModelRequest] = []
        self._response = response or ModelResponse(
            content="fake response",
            usage=ModelUsage(input_tokens=10, output_tokens=5),
            provider=name,
            model_id="provider-model-v1",
            finish_reason="stop",
        )

    async def complete(self, request: ModelRequest) -> ModelResponse:
        self.calls.append(request)
        return self._response


def build_service(
    *,
    provider_name: str = "fake",
    providers: dict[str, FakeProvider] | None = None,
    response: ModelResponse | None = None,
    allowlist: frozenset[str] | None = None,
) -> tuple[
    LLMGatewayService,
    ModelDefinition,
    UUID,
    dict[str, FakeProvider],
]:
    model = ModelDefinition(
        id="platform-model",
        provider=provider_name,
        provider_model_id="provider-model-v1",
        display_name="Platform Model",
        context_window=32_000,
        max_output_tokens=4_000,
        capabilities=ModelCapability(supports_json_output=True),
        pricing=ModelPricing(
            input_cost_per_million_tokens=Decimal("0"),
            output_cost_per_million_tokens=Decimal("0"),
        ),
    )

    catalog = ModelCatalog()
    catalog.register(model)

    tenant_id = uuid4()
    policy = ModelAccessPolicy(
        {
            tenant_id: (
                allowlist if allowlist is not None else frozenset({model.id})
            )
        }
    )

    if providers is None:
        providers = {provider_name: FakeProvider(name=provider_name, response=response)}

    service = LLMGatewayService(
        catalog=catalog,
        router=ModelRouter(catalog),
        policy=policy,
        providers=providers,
    )

    return service, model, tenant_id, providers


def make_request(
    *,
    tenant_id: UUID | None,
    trusted: bool = True,
    model_id: str = "platform-model",
    max_tokens: int = 100,
) -> ModelRequest:
    return ModelRequest(
        system_prompt="You are a helpful assistant.",
        user_prompt="Assess the request.",
        model_id=model_id,
        temperature=0.2,
        max_tokens=max_tokens,
        tenant_id=tenant_id if trusted else None,
        execution_id=uuid4() if trusted else None,
        agent_id="architecture-advisor" if trusted else None,
    )


@pytest.mark.asyncio
async def test_valid_request_reaches_correct_provider() -> None:
    fake = FakeProvider(name="fake")
    other = FakeProvider(name="other")
    service, model, tenant_id, _ = build_service(
        providers={"fake": fake, "other": other},
    )

    response = await service.complete(make_request(tenant_id=tenant_id))

    assert response.content == "fake response"
    assert len(fake.calls) == 1
    assert other.calls == []
    assert fake.calls[0].model_id == model.provider_model_id


@pytest.mark.asyncio
async def test_missing_trusted_execution_context_is_rejected() -> None:
    service, _, _, providers = build_service()

    with pytest.raises(PermissionError, match="Trusted execution context"):
        await service.complete(make_request(tenant_id=None, trusted=False))

    assert providers["fake"].calls == []


@pytest.mark.asyncio
async def test_unauthorized_model_is_rejected_before_provider_invocation() -> None:
    service, _, tenant_id, providers = build_service(
        allowlist=frozenset({"other-model"}),
    )

    with pytest.raises(PermissionError, match="not authorized"):
        await service.complete(make_request(tenant_id=tenant_id))

    assert providers["fake"].calls == []


@pytest.mark.asyncio
async def test_unavailable_provider_returns_controlled_failure() -> None:
    unrelated = FakeProvider(name="fake")
    service, _, tenant_id, _ = build_service(
        provider_name="missing",
        providers={"fake": unrelated},
    )

    with pytest.raises(RuntimeError, match="provider is unavailable"):
        await service.complete(make_request(tenant_id=tenant_id))

    assert unrelated.calls == []


@pytest.mark.asyncio
async def test_provider_response_is_normalized_to_platform_model_id() -> None:
    provider_response = ModelResponse(
        content='{"status":"ok"}',
        usage=ModelUsage(input_tokens=7, output_tokens=3),
        provider="upstream-sdk",
        model_id="provider-model-v1",
        finish_reason="stop",
    )
    service, model, tenant_id, _ = build_service(response=provider_response)

    response = await service.complete(make_request(tenant_id=tenant_id))

    assert response.model_id == model.id
    assert response.provider == "fake"
    assert response.usage == provider_response.usage


@pytest.mark.asyncio
async def test_requested_output_tokens_cannot_exceed_catalog_limit() -> None:
    service, model, tenant_id, providers = build_service()

    await service.complete(
        make_request(tenant_id=tenant_id, max_tokens=100_000),
    )

    assert providers["fake"].calls[0].max_tokens == model.max_output_tokens
