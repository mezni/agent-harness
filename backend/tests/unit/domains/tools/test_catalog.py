
import pytest

from agent_harness.domains.tools.enums import (
    ToolOperationType,
    ToolRiskLevel,
    ToolStatus,
    ToolType,
)
from agent_harness.domains.tools.exceptions import (
    ToolDefinitionValidationError,
)
from agent_harness.domains.tools.models import ToolDefinition
from agent_harness.domains.tools.registry import InMemoryToolRegistry
from agent_harness.domains.tools.services.catalog import (
    ToolCatalogService,
)


def create_definition():
    return ToolDefinition(
        id="github.read_repository",
        name="Read Repository",
        version="1.0.0",
        description="Read repository metadata and contents.",
        tool_type=ToolType.GITHUB,
        operation_type=ToolOperationType.READ,
        risk_level=ToolRiskLevel.LOW,
        status=ToolStatus.DRAFT,
        input_schema={"type": "object"},
        output_schema={"type": "object"},
    )


@pytest.mark.asyncio
async def test_register_and_activate_tool():
    registry = InMemoryToolRegistry()
    service = ToolCatalogService(registry)

    definition = create_definition()

    await service.register_tool(definition)

    activated = await service.activate_tool(
        definition.id,
        definition.version,
    )

    assert activated.status == ToolStatus.ACTIVE


@pytest.mark.asyncio
async def test_registration_requires_draft_status():
    registry = InMemoryToolRegistry()
    service = ToolCatalogService(registry)

    definition = create_definition().model_copy(
        update={"status": ToolStatus.ACTIVE}
    )

    with pytest.raises(ToolDefinitionValidationError):
        await service.register_tool(definition)


@pytest.mark.asyncio
async def test_disable_tool():
    registry = InMemoryToolRegistry()
    service = ToolCatalogService(registry)

    definition = create_definition()

    await service.register_tool(definition)

    disabled = await service.disable_tool(
        definition.id,
        definition.version,
    )

    assert disabled.status == ToolStatus.DISABLED

