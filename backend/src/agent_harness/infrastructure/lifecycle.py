from dataclasses import dataclass

from aio_pika.abc import AbstractRobustConnection
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine

from agent_harness.core.config import create_database_engines, get_settings
from agent_harness.infrastructure.cache.redis_client import (
    create_redis_client,
)
from agent_harness.infrastructure.messaging.publisher import MessagePublisher
from agent_harness.infrastructure.messaging.rabbitmq import (
    create_rabbitmq_publisher,
)
from agent_harness.infrastructure.storage.s3_storage import S3ObjectStorage


@dataclass
class InfrastructureResources:
    redis: Redis
    rabbitmq_connection: AbstractRobustConnection
    message_publisher: MessagePublisher
    object_storage: S3ObjectStorage
    database_engines: dict[str, AsyncEngine]

    async def close(self) -> None:
        try:
            await self.rabbitmq_connection.close()
        finally:
            await self.redis.aclose()


async def create_infrastructure_resources() -> InfrastructureResources:
    settings = get_settings()
    redis_client = create_redis_client()
    rabbitmq_connection: AbstractRobustConnection | None = None
    object_storage = S3ObjectStorage()

    try:
        await redis_client.ping()

        rabbitmq_connection, publisher = await create_rabbitmq_publisher()

        await object_storage.ensure_bucket_exists()

        database_engines = create_database_engines(settings)

        return InfrastructureResources(
            redis=redis_client,
            rabbitmq_connection=rabbitmq_connection,
            message_publisher=publisher,
            object_storage=object_storage,
            database_engines=database_engines,
        )

    except Exception:
        if rabbitmq_connection is not None:
            await rabbitmq_connection.close()

        await redis_client.aclose()
        raise
