from datetime import UTC, datetime

from fastapi import APIRouter

from agent_harness.core.config import get_settings

router = APIRouter(tags=["Health"])


@router.get("/health/live")
async def liveness() -> dict[str, str]:
    return {
        "status": "alive",
        "service": "agent-harness-api",
    }


@router.get("/health/ready")
async def readiness() -> dict[str, str]:
    settings = get_settings()

    return {
        "status": "ready",
        "environment": settings.app_env,
        "timestamp": datetime.now(UTC).isoformat(),
    }
