
import pytest

from agent_harness.domains.tools.enums import (
    ToolOperationType,
    ToolRiskLevel,
    ToolStatus,
    ToolType,
)
from agent_harness.domains.tools.exceptions import (
    ToolAlreadyRegisteredError,
    ToolNotFoundError,
    ToolRegistryConflictError,
)
from agent_harness.domains.tools.models import ToolDefinition
from agent_harness.domains.tools.registry import InMemoryToolRegistry


def create_definition(
    version: str = "1.0.0",
    status: ToolStatus = ToolStatus.DRAFT,
) -> ToolDefinition:
    return ToolDefinition(
        id="github.read_repository",
        name="Read Repository",
        version=version,
        description="Read repository metadata and contents.",
        tool_type=ToolType.GITHUB,
        operation_type=ToolOperationType.READ,
        risk_level=ToolRiskLevel.LOW,
        status=status,
        input_schema={
            "type": "object",
            "properties": {
                "repository": {"type": "string"}
            },
            "required": ["repository"],
            "additionalProperties": False,
        },
        output_schema={
            "type": "object",
            "properties": {
                "name": {"type": "string"}
            },
            "required": ["name"],
            "additionalProperties": False,
        },
    )


@pytest.mark.asyncio
async def test_register_and_get_tool():
    registry = InMemoryToolRegistry()
    definition = create_definition()

    await registry.register(definition)

    result = await registry.get(
        definition.id,
        definition.version,
    )

    assert result == definition


@pytest.mark.asyncio
async def test_duplicate_registration_is_rejected():
    registry = InMemoryToolRegistry()
    definition = create_definition()

    await registry.register(definition)

    with pytest.raises(ToolAlreadyRegisteredError):
        await registry.register(definition)


@pytest.mark.asyncio
async def test_different_versions_can_be_registered():
    registry = InMemoryToolRegistry()

    await registry.register(create_definition("1.0.0"))
    await registry.register(create_definition("1.1.0"))

    versions = await registry.list_versions(
        "github.read_repository"
    )

    assert len(versions) == 2
    assert [item.version for item in versions] == [
        "1.0.0",
        "1.1.0",
    ]


@pytest.mark.asyncio
async def test_missing_tool_raises_not_found():
    registry = InMemoryToolRegistry()

    with pytest.raises(ToolNotFoundError):
        await registry.get(
            "github.unknown",
            "1.0.0",
        )


@pytest.mark.asyncio
async def test_list_active_excludes_draft_tools():
    registry = InMemoryToolRegistry()

    await registry.register(create_definition())
    await registry.register(
        create_definition(
            version="2.0.0",
            status=ToolStatus.ACTIVE,
        )
    )

    active = await registry.list_active()

    assert len(active) == 1
    assert active[0].version == "2.0.0"


@pytest.mark.asyncio
async def test_disable_tool():
    registry = InMemoryToolRegistry()

    definition = create_definition(
        status=ToolStatus.ACTIVE
    )

    await registry.register(definition)

    updated = await registry.update_status(
        definition.id,
        definition.version,
        ToolStatus.DISABLED,
    )

    assert updated.status == ToolStatus.DISABLED


@pytest.mark.asyncio
async def test_disabled_tool_cannot_be_reactivated():
    registry = InMemoryToolRegistry()

    definition = create_definition(
        status=ToolStatus.DISABLED
    )

    await registry.register(definition)

    with pytest.raises(ToolRegistryConflictError):
        await registry.update_status(
            definition.id,
            definition.version,
            ToolStatus.ACTIVE,
        )


@pytest.mark.asyncio
async def test_invalid_schema_is_rejected():
    registry = InMemoryToolRegistry()

    definition = create_definition().model_copy(
        update={
            "input_schema": {"type": "invalid"}
        }
    )

    with pytest.raises(Exception):
        await registry.register(definition)

