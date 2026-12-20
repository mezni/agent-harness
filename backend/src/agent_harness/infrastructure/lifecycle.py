from dataclasses import dataclass

from aio_pika.abc import AbstractRobustConnection
from redis.asyncio import Redis

from agent_harness.infrastructure.cache.redis_client import (
    create_redis_client,
)
from agent_harness.infrastructure.messaging.publisher import MessagePublisher
from agent_harness.infrastructure.messaging.rabbitmq import (
    RabbitMQPublisher,
    create_rabbitmq_publisher,
)


@dataclass
class InfrastructureResources:
    redis: Redis
    rabbitmq_connection: AbstractRobustConnection
    message_publisher: MessagePublisher

    async def close(self) -> None:
        await self.rabbitmq_connection.close()
        await self.redis.aclose()


async def create_infrastructure_resources() -> InfrastructureResources:
    redis_client = create_redis_client()
    rabbitmq_connection: AbstractRobustConnection | None = None

    try:
        await redis_client.ping()

        rabbitmq_connection, publisher = await create_rabbitmq_publisher()

        return InfrastructureResources(
            redis=redis_client,
            rabbitmq_connection=rabbitmq_connection,
            message_publisher=publisher,
        )

    except Exception:
        if rabbitmq_connection is not None:
            await rabbitmq_connection.close()

        await redis_client.aclose()
        raise
