
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Mapping

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from agent_harness.domains.tools.adapters.database.config import (
    DatabaseOperationMode,
    DatabaseToolConfig,
)
from agent_harness.domains.tools.adapters.database.exceptions import (
    DatabaseAdapterError,
    DatabaseExecutionError,
    DatabaseQueryTimeoutError,
    DatabaseResultLimitError,
)
from agent_harness.domains.tools.adapters.database.query_catalog import (
    DatabaseQueryCatalog,
)
from agent_harness.domains.tools.adapters.database.result_serializer import (
    serialize_database_rows,
)
from agent_harness.domains.tools.models import ToolInvocation

logger = logging.getLogger(__name__)


class PostgreSQLToolAdapter:
    tool_type = "DATABASE"

    def __init__(
        self,
        *,
        config: DatabaseToolConfig,
        query_catalog: DatabaseQueryCatalog,
        engines: Mapping[str, AsyncEngine],
    ) -> None:
        self._config = config
        self._query_catalog = query_catalog
        self._engines = engines

    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]:
        if invocation.tool_id != self._config.tool_id:
            raise DatabaseExecutionError(
                "Database tool identity mismatch."
            )

        if self._config.database_id not in self._engines:
            raise DatabaseExecutionError(
                "Configured database is unavailable."
            )

        query_id = invocation.arguments.get("query_id")

        if not isinstance(query_id, str):
            raise DatabaseExecutionError(
                "Invalid database query identifier."
            )

        query = self._query_catalog.get(query_id)

        if query.tool_id != self._config.tool_id:
            raise DatabaseExecutionError(
                "Query is not registered for this tool."
            )

        if query.database_id != self._config.database_id:
            raise DatabaseExecutionError(
                "Query database does not match tool configuration."
            )

        if query.operation_mode != self._config.operation_mode:
            raise DatabaseExecutionError(
                "Query operation mode does not match configuration."
            )

        parameters = invocation.arguments.get("parameters", {})

        if not isinstance(parameters, dict):
            raise DatabaseExecutionError(
                "Database query parameters must be an object."
            )

        try:
            query.validate_parameters(parameters)
        except ValueError as exc:
            raise DatabaseExecutionError(
                "Database query parameters are invalid."
            ) from exc

        if (
            self._config.require_tenant_context
            and not invocation.tenant_id
        ):
            raise DatabaseExecutionError(
                "Tenant context is required."
            )

        engine = self._engines[self._config.database_id]

        try:
            async with asyncio.timeout(
                self._config.query_timeout_seconds
            ):
                return await self._execute_query(
                    engine=engine,
                    query=query,
                    parameters=parameters,
                    tenant_id=str(invocation.tenant_id),
                )

        except TimeoutError as exc:
            raise DatabaseQueryTimeoutError(
                "Database query exceeded its execution deadline."
            ) from exc

        except asyncio.CancelledError:
            raise

        except DatabaseAdapterError:
            raise

        except Exception as exc:
            logger.exception(
                "Database tool execution failed",
                extra={
                    "tool_id": invocation.tool_id,
                    "execution_id": str(invocation.execution_id),
                    "tenant_id": str(invocation.tenant_id),
                    "query_id": query.query_id,
                },
            )

            raise DatabaseExecutionError(
                "Database operation could not be completed."
            ) from exc

    async def _execute_query(
        self,
        *,
        engine: AsyncEngine,
        query,
        parameters: dict[str, Any],
        tenant_id: str,
    ) -> dict[str, Any]:
        async with engine.connect() as connection:
            async with connection.begin():
                # Set transaction-local tenant context.
                # PostgreSQL RLS policies must use this context.
                await connection.execute(
                    text(
                        "SELECT set_config("
                        "'app.tenant_id', :tenant_id, true"
                        ")"
                    ),
                    {"tenant_id": tenant_id},
                )

                if (
                    self._config.operation_mode
                    == DatabaseOperationMode.READ_ONLY
                ):
                    await connection.execute(
                        text("SET TRANSACTION READ ONLY")
                    )

                result = await connection.execute(
                    text(query.sql),
                    parameters,
                )

                if result.returns_rows:
                    rows = result.mappings().fetchmany(
                        self._config.max_rows + 1
                    )

                    if len(rows) > self._config.max_rows:
                        raise DatabaseResultLimitError(
                            "Database result exceeds the row limit."
                        )

                    output = serialize_database_rows(
                        [dict(row) for row in rows]
                    )

                else:
                    output = {
                        "rows": [],
                        "row_count": result.rowcount,
                    }

                encoded = json.dumps(
                    output,
                    ensure_ascii=False,
                    allow_nan=False,
                    separators=(",", ":"),
                ).encode("utf-8")

                if len(encoded) > self._config.max_result_bytes:
                    raise DatabaseResultLimitError(
                        "Database result exceeds the size limit."
                    )

                return output

    async def health_check(self) -> bool:
        engine = self._engines.get(
            self._config.database_id
        )

        if engine is None:
            return False

        try:
            async with asyncio.timeout(5):
                async with engine.connect() as connection:
                    await connection.execute(text("SELECT 1"))

            return True

        except asyncio.CancelledError:
            raise

        except Exception:
            return False

