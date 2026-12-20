from agent_harness.domains.identity.models import Tenant, User


def test_tenant_model_metadata() -> None:
    assert Tenant.__tablename__ == "tenants"


def test_user_model_metadata() -> None:
    assert User.__tablename__ == "users"
