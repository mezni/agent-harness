from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest

from agent_harness.domains.tools.enums import (
    AuthorizationEffect,
    ToolOperationType,
    ToolRiskLevel,
    ToolStatus,
    ToolType,
)
from agent_harness.domains.tools.models import (
    ToolDefinition,
    ToolInvocation,
)
from agent_harness.domains.tools.policies import ToolPermission
from agent_harness.domains.tools.services.authorization import (
    DefaultToolAuthorizationService,
)
from agent_harness.domains.tools.services.in_memory_permissions import (
    InMemoryToolPermissionRepository,
)


@dataclass(frozen=True)
class FakeIdentity:
    subject_id: str
    tenant_id: UUID


def create_definition(
    risk_level=ToolRiskLevel.LOW,
    requires_approval=False,
    status=ToolStatus.ACTIVE,
):
    return ToolDefinition(
        id="github.read_repository",
        name="Read Repository",
        version="1.0.0",
        description="Read repository metadata and contents.",
        tool_type=ToolType.GITHUB,
        operation_type=ToolOperationType.READ,
        risk_level=risk_level,
        requires_approval=requires_approval,
        status=status,
        input_schema={"type": "object"},
        output_schema={"type": "object"},
    )


def create_invocation(
    tenant_id,
    resource_identifier="acme/project-a",
):
    return ToolInvocation(
        invocation_id=uuid4(),
        execution_id=uuid4(),
        tenant_id=tenant_id,
        agent_id="software-developer",
        agent_version="1.0.0",
        tool_id="github.read_repository",
        tool_version="1.0.0",
        resource_identifier=resource_identifier,
        arguments={
            "repository": resource_identifier,
        },
        correlation_id="test-correlation",
    )


def create_permission(
    tenant_id,
    subject_id="user-123",
    tool_id="github.read_repository",
    agent_id=None,
    resource_scope="acme/",
    enabled=True,
    operations=frozenset(
        {
            ToolOperationType.READ,
        }
    ),
):
    return ToolPermission(
        permission_id=uuid4(),
        tenant_id=tenant_id,
        subject_id=subject_id,
        tool_id=tool_id,
        agent_id=agent_id,
        allowed_operations=operations,
        resource_scope=resource_scope,
        enabled=enabled,
    )


@pytest.mark.asyncio
async def test_authorized_operation_is_allowed():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    permission = create_permission(tenant_id)

    repository = InMemoryToolPermissionRepository([permission])

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.ALLOW


@pytest.mark.asyncio
async def test_missing_permission_is_denied():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    repository = InMemoryToolPermissionRepository()
    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.DENY
    assert decision.reason_code == "PERMISSION_NOT_GRANTED"


@pytest.mark.asyncio
async def test_tenant_mismatch_is_denied():
    identity_tenant = uuid4()
    invocation_tenant = uuid4()

    identity = FakeIdentity("user-123", identity_tenant)

    repository = InMemoryToolPermissionRepository()
    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(invocation_tenant),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.DENY
    assert decision.reason_code == "TENANT_MISMATCH"


@pytest.mark.asyncio
async def test_disabled_tool_is_denied():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    repository = InMemoryToolPermissionRepository([create_permission(tenant_id)])

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(status=ToolStatus.DISABLED),
    )

    assert decision.effect == AuthorizationEffect.DENY
    assert decision.reason_code == "TOOL_NOT_ACTIVE"


@pytest.mark.asyncio
async def test_wrong_operation_is_denied():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    permission = create_permission(
        tenant_id,
        operations=frozenset(
            {
                ToolOperationType.WRITE,
            }
        ),
    )

    repository = InMemoryToolPermissionRepository([permission])

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.DENY


@pytest.mark.asyncio
async def test_resource_outside_scope_is_denied():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    repository = InMemoryToolPermissionRepository(
        [
            create_permission(
                tenant_id,
                resource_scope="acme/project-a",
            )
        ]
    )

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(
            tenant_id,
            resource_identifier="acme/project-b",
        ),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.DENY


@pytest.mark.asyncio
async def test_agent_specific_permission_is_enforced():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    repository = InMemoryToolPermissionRepository(
        [
            create_permission(
                tenant_id,
                agent_id="another-agent",
            )
        ]
    )

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.DENY


@pytest.mark.asyncio
async def test_high_risk_operation_requires_approval():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    repository = InMemoryToolPermissionRepository([create_permission(tenant_id)])

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(
            risk_level=ToolRiskLevel.HIGH,
        ),
    )

    assert decision.effect == AuthorizationEffect.REQUIRE_APPROVAL


@pytest.mark.asyncio
async def test_disabled_permission_is_ignored():
    tenant_id = uuid4()
    identity = FakeIdentity("user-123", tenant_id)

    repository = InMemoryToolPermissionRepository(
        [
            create_permission(
                tenant_id,
                enabled=False,
            )
        ]
    )

    service = DefaultToolAuthorizationService(repository)

    decision = await service.authorize(
        identity=identity,
        invocation=create_invocation(tenant_id),
        definition=create_definition(),
    )

    assert decision.effect == AuthorizationEffect.DENY
