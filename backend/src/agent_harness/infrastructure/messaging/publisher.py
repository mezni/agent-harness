from typing import Protocol

from agent_harness.infrastructure.messaging.contracts import (
    MessageEnvelope,
)


class MessagePublisher(Protocol):
    async def publish(
        self,
        message: MessageEnvelope,
        routing_key: str,
    ) -> None: ...
