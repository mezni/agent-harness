import pytest

from agent_harness.infrastructure.lifecycle import (
    create_infrastructure_resources,
)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_infrastructure_connections() -> None:
    resources = await create_infrastructure_resources()

    try:
        assert await resources.redis.ping()

        assert not resources.rabbitmq_connection.is_closed

    finally:
        await resources.close()
