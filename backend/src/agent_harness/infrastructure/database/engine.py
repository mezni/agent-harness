from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from agent_harness.core.config import get_settings


def create_database_engine() -> AsyncEngine:
    settings = get_settings()

    return create_async_engine(
        settings.database_url,
        echo=False,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=1800,
    )
