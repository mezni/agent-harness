from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from agent_harness.domains.tools.enums import (
    AuthorizationEffect,
    ToolOperationType,
    ToolRiskLevel,
    ToolStatus,
    ToolType,
)
from agent_harness.domains.tools.models import ToolDefinition, ToolInvocation
from agent_harness.domains.tools.registry import InMemoryToolRegistry
from agent_harness.domains.tools.services.adapters import (
    InMemoryToolAdapterRegistry,
)
from agent_harness.domains.tools.services.execution import (
    ToolExecutionGatewayService,
)
from agent_harness.domains.tools.validation import ToolPayloadValidator


@pytest.fixture
def tenant_id():
    return uuid4()


@pytest.fixture
def identity(tenant_id):
    return SimpleNamespace(
        subject_id="subject-1",
        tenant_id=tenant_id,
    )


@pytest.fixture
def definition() -> ToolDefinition:
    return ToolDefinition(
        id="github.read_repository",
        name="Read Repository",
        version="1.0.0",
        description="Read repository metadata and contents.",
        tool_type=ToolType.GITHUB,
        operation_type=ToolOperationType.READ,
        risk_level=ToolRiskLevel.LOW,
        status=ToolStatus.ACTIVE,
        timeout_seconds=1,
        input_schema={
            "type": "object",
            "properties": {"repository": {"type": "string"}},
            "required": ["repository"],
            "additionalProperties": False,
        },
        output_schema={
            "type": "object",
            "properties": {"result": {"type": "string"}},
            "required": ["result"],
            "additionalProperties": False,
        },
    )


@pytest.fixture
async def registry(definition: ToolDefinition) -> InMemoryToolRegistry:
    registry = InMemoryToolRegistry()
    await registry.register(definition)
    return registry


@pytest.fixture
def adapter() -> AsyncMock:
    adapter = AsyncMock()
    adapter.tool_type = "github"
    return adapter


@pytest.fixture
def adapter_registry(adapter: AsyncMock) -> InMemoryToolAdapterRegistry:
    registry = InMemoryToolAdapterRegistry()
    registry.register(tool_id="github.read_repository", tool_type="github", adapter=adapter)
    return registry


@pytest.fixture
def authorization_service() -> AsyncMock:
    service = AsyncMock()
    service.authorize.return_value = Mock(
        effect=AuthorizationEffect.ALLOW,
        reason_code=None,
    )
    return service


@pytest.fixture
def audit_recorder() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def invocation(tenant_id) -> ToolInvocation:
    return ToolInvocation(
        invocation_id=uuid4(),
        execution_id=uuid4(),
        tenant_id=tenant_id,
        agent_id="github-assistant",
        agent_version="1.0.0",
        resource_identifier="example/project",
        tool_id="github.read_repository",
        tool_version="1.0.0",
        arguments={"repository": "example/project"},
        correlation_id="test-correlation",
    )


@pytest.fixture
def invalid_invocation(tenant_id) -> ToolInvocation:
    return ToolInvocation(
        invocation_id=uuid4(),
        execution_id=uuid4(),
        tenant_id=tenant_id,
        agent_id="github-assistant",
        agent_version="1.0.0",
        resource_identifier="example/project",
        tool_id="github.read_repository",
        tool_version="1.0.0",
        arguments={},
        correlation_id="test-correlation",
    )


@pytest.fixture
def payload_validator() -> ToolPayloadValidator:
    return ToolPayloadValidator(
        max_input_bytes=256 * 1024,
        max_output_bytes=1024 * 1024,
        max_nesting_depth=32,
    )


@pytest.fixture
def gateway(
    registry: InMemoryToolRegistry,
    authorization_service: AsyncMock,
    adapter_registry: InMemoryToolAdapterRegistry,
    audit_recorder: AsyncMock,
    payload_validator: ToolPayloadValidator,
) -> ToolExecutionGatewayService:
    return ToolExecutionGatewayService(
        registry=registry,
        authorization_service=authorization_service,
        adapter_registry=adapter_registry,
        audit_recorder=audit_recorder,
        payload_validator=payload_validator,
    )
