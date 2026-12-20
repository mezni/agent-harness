import pytest
from sqlalchemy import text

from agent_harness.infrastructure.database.engine import (
    create_database_engine,
)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_database_connection() -> None:
    engine = create_database_engine()

    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))

        assert result.scalar_one() == 1
    finally:
        await engine.dispose()
