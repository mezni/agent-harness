from uuid import uuid4

from agent_harness.core.security.authorization import (
    AuthorizationResource,
    AuthorizationService,
)
from agent_harness.domains.identity.identity_context import (
    IdentityContext,
    IdentityType,
)
from agent_harness.domains.identity.permissions import Permission


def test_architect_can_read_projects() -> None:
    identity = IdentityContext(
        subject_id="user-123",
        identity_type=IdentityType.HUMAN,
        roles=frozenset({"architect"}),
    )

    service = AuthorizationService()

    assert service.has_permission(identity, Permission.PROJECT_READ)


def test_viewer_cannot_execute_agents() -> None:
    identity = IdentityContext(
        subject_id="user-456",
        identity_type=IdentityType.HUMAN,
        roles=frozenset({"viewer"}),
    )

    service = AuthorizationService()

    assert not service.has_permission(identity, Permission.AGENT_EXECUTE)


def test_tenant_mismatch_is_denied() -> None:
    identity = IdentityContext(
        subject_id="user-123",
        identity_type=IdentityType.HUMAN,
        tenant_id=uuid4(),
        roles=frozenset({"tenant_admin"}),
    )

    resource = AuthorizationResource(
        resource_type="project",
        tenant_id=uuid4(),
    )

    service = AuthorizationService()

    try:
        service.authorize(
            identity,
            Permission.PROJECT_READ,
            resource,
        )
    except PermissionError:
        pass
    else:
        raise AssertionError("Tenant mismatch must be denied")
