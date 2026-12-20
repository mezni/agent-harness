from fastapi import Request
from redis.asyncio import Redis

from agent_harness.infrastructure.messaging.publisher import MessagePublisher


def get_redis(request: Request) -> Redis:
    return request.app.state.infrastructure.redis


def get_message_publisher(request: Request) -> MessagePublisher:
    return request.app.state.infrastructure.message_publisher
