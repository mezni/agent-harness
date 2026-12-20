import json

import aio_pika
from aio_pika import DeliveryMode, ExchangeType, Message
from aio_pika.abc import AbstractExchange

from agent_harness.core.config import get_settings
from agent_harness.infrastructure.messaging.contracts import (
    MessageEnvelope,
)


class RabbitMQPublisher:
    def __init__(self, exchange: AbstractExchange) -> None:
        self._exchange = exchange

    async def publish(
        self,
        message: MessageEnvelope,
        routing_key: str,
    ) -> None:
        body = message.model_dump_json().encode("utf-8")

        await self._exchange.publish(
            Message(
                body=body,
                content_type="application/json",
                delivery_mode=DeliveryMode.PERSISTENT,
                message_id=str(message.message_id),
                correlation_id=(str(message.correlation_id) if message.correlation_id else None),
                type=message.message_type,
                headers={
                    "schema_version": message.schema_version,
                    "tenant_id": (str(message.tenant_id) if message.tenant_id else None),
                },
            ),
            routing_key=routing_key,
            mandatory=True,
        )


async def create_rabbitmq_publisher() -> tuple[
    aio_pika.abc.AbstractRobustConnection,
    RabbitMQPublisher,
]:
    settings = get_settings()

    connection = await aio_pika.connect_robust(
        settings.rabbitmq_url,
        timeout=10,
    )

    channel = await connection.channel(
        publisher_confirms=True,
        on_return_raises=True,
    )

    exchange = await channel.declare_exchange(
        settings.rabbitmq_exchange_name,
        type=ExchangeType.TOPIC,
        durable=True,
    )

    return connection, RabbitMQPublisher(exchange)
