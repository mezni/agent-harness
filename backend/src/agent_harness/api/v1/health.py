from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from agent_harness.infrastructure.database.session import get_db_session

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/live")
async def liveness() -> dict[str, str]:
    return {"status": "alive"}


@router.get("/ready")
async def readiness(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> dict[str, str]:
    try:
        await session.execute(text("SELECT 1"))
        await request.app.state.infrastructure.redis.ping()

        rabbitmq_connection = request.app.state.infrastructure.rabbitmq_connection

        rabbitmq_is_connected = not getattr(rabbitmq_connection, "is_closed", True)
        if not rabbitmq_is_connected:
            raise RuntimeError("RabbitMQ connection is unavailable")

        storage_healthy = await request.app.state.infrastructure.object_storage.health_check()
        if not storage_healthy:
            raise RuntimeError("Object storage is unavailable")

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="One or more infrastructure dependencies are unavailable",
        ) from exc

    return {
        "status": "ready",
        "database": "healthy",
        "redis": "healthy",
        "rabbitmq": "healthy",
        "object_storage": "healthy",
    }
