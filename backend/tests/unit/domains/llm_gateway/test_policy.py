from uuid import uuid4

import pytest

from agent_harness.domains.llm_gateway.policies import (
    ModelAccessContext,
    ModelAccessPolicy,
)


def test_explicitly_approved_tenant_model_combination_is_allowed() -> None:
    tenant_id = uuid4()
    policy = ModelAccessPolicy({tenant_id: frozenset({"approved-model"})})

    policy.authorize(
        ModelAccessContext(
            tenant_id=tenant_id,
            agent_id="architecture-advisor",
            model_id="approved-model",
        )
    )


def test_unconfigured_tenant_is_denied() -> None:
    policy = ModelAccessPolicy({uuid4(): frozenset({"approved-model"})})

    with pytest.raises(PermissionError, match="not authorized"):
        policy.authorize(
            ModelAccessContext(
                tenant_id=uuid4(),
                agent_id="architecture-advisor",
                model_id="approved-model",
            )
        )


def test_tenant_cannot_use_model_outside_allowlist() -> None:
    tenant_id = uuid4()
    policy = ModelAccessPolicy({tenant_id: frozenset({"approved-model"})})

    with pytest.raises(PermissionError, match="not authorized"):
        policy.authorize(
            ModelAccessContext(
                tenant_id=tenant_id,
                agent_id="architecture-advisor",
                model_id="other-model",
            )
        )
