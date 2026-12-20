from agent_harness.core.contracts.model_client import (
    ModelClient,
    ModelRequest,
    ModelResponse,
)
from agent_harness.domains.llm_gateway.catalog import ModelCatalog
from agent_harness.domains.llm_gateway.policies import (
    ModelAccessContext,
    ModelAccessPolicy,
)
from agent_harness.domains.llm_gateway.routing import ModelRouter
from agent_harness.infrastructure.llm_providers.base import LLMProvider


class LLMGatewayService(ModelClient):
    def __init__(
        self,
        catalog: ModelCatalog,
        router: ModelRouter,
        policy: ModelAccessPolicy,
        providers: dict[str, LLMProvider],
    ) -> None:
        self._catalog = catalog
        self._router = router
        self._policy = policy
        self._providers = providers

    async def complete(
        self,
        request: ModelRequest,
    ) -> ModelResponse:
        if (
            request.tenant_id is None
            or request.execution_id is None
            or request.agent_id is None
        ):
            raise PermissionError(
                "Trusted execution context is required."
            )

        decision = self._router.resolve(request.model_id)
        model = decision.selected_model

        self._policy.authorize(
            ModelAccessContext(
                tenant_id=request.tenant_id,
                agent_id=request.agent_id,
                model_id=model.id,
            )
        )

        provider = self._providers.get(model.provider)

        if provider is None:
            raise RuntimeError("Model provider is unavailable.")

        normalized_request = ModelRequest(
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
            model_id=model.provider_model_id,
            temperature=request.temperature,
            max_tokens=min(
                request.max_tokens,
                model.max_output_tokens,
            ),
            tenant_id=request.tenant_id,
            execution_id=request.execution_id,
            agent_id=request.agent_id,
            response_format=request.response_format,
            metadata=request.metadata,
        )

        response = await provider.complete(normalized_request)

        return ModelResponse(
            content=response.content,
            usage=response.usage,
            provider=model.provider,
            model_id=model.id,
            finish_reason=response.finish_reason,
        )
