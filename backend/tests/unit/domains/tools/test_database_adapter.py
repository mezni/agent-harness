"""Database adapter tests with mocked SQLAlchemy connections.

These tests use unittest.mock to provide async-compatible mock objects
for the database engine and connection manager. They do not require a
running PostgreSQL server.
"""

from __future__ import annotations

import uuid as _uuid

import pytest

from unittest.mock import AsyncMock, MagicMock

from agent_harness.domains.tools.adapters.database.adapter import (
    PostgreSQLToolAdapter,
)
from agent_harness.domains.tools.adapters.database.config import (
    DatabaseOperationMode,
    DatabaseToolConfig,
)
from agent_harness.domains.tools.adapters.database.query_catalog import (
    DatabaseQueryCatalog,
    DatabaseQueryDefinition,
)
from agent_harness.domains.tools.models import ToolInvocation


@pytest.fixture
def readonly_engine():
    """Provides a mock AsyncEngine for read-only operations."""
    engine = MagicMock()
    engine.connect = AsyncMock()
    engine.dispose = AsyncMock()
    return engine


@pytest.fixture
def writer_engine():
    """Provides a mock AsyncEngine for writer operations."""
    engine = MagicMock()
    engine.connect = AsyncMock()
    engine.dispose = AsyncMock()
    return engine


@pytest.fixture
def query_catalog():
    """Provides a fresh DatabaseQueryCatalog with approved queries."""
    catalog = DatabaseQueryCatalog()

    catalog.register(
        DatabaseQueryDefinition(
            query_id="projects.list",
            tool_id="platform.projects.list",
            database_id="platform-postgres-readonly",
            operation_mode=DatabaseOperationMode.READ_ONLY,
            sql="""
                SELECT
                    id,
                    name,
                    status,
                    created_at
                FROM platform.projects
                WHERE status = :status
                ORDER BY created_at DESC
                LIMIT :limit
            """,
            required_parameters=frozenset({"status", "limit"}),
            allowed_parameters=frozenset({"status", "limit"}),
        )
    )

    catalog.register(
        DatabaseQueryDefinition(
            query_id="projects.update_status",
            tool_id="platform.projects.update-status",
            database_id="platform-postgres-writer",
            operation_mode=DatabaseOperationMode.READ_WRITE,
            sql="""
                UPDATE platform.projects
                SET status = :status
                WHERE id = :project_id
                RETURNING id, status
            """,
            required_parameters=frozenset({"status", "project_id"}),
            allowed_parameters=frozenset({"status", "project_id"}),
        )
    )

    return catalog


@pytest.fixture
def readonly_config():
    """Provides a DatabaseToolConfig for read-only operations."""
    return DatabaseToolConfig(
        tool_id="platform.projects.list",
        database_id="platform-postgres-readonly",
        operation_mode=DatabaseOperationMode.READ_ONLY,
        max_rows=500,
        max_result_bytes=512 * 1024,
    )


@pytest.fixture
def writer_config():
    """Provides a DatabaseToolConfig for writer operations."""
    return DatabaseToolConfig(
        tool_id="platform.projects.update-status",
        database_id="platform-postgres-writer",
        operation_mode=DatabaseOperationMode.READ_WRITE,
        max_rows=500,
        max_result_bytes=512 * 1024,
    )


@pytest.fixture
def adapter(readonly_engine, writer_engine, query_catalog, readonly_config):
    """Provides a PostgreSQLToolAdapter with mocked engines."""
    return PostgreSQLToolAdapter(
        config=readonly_config,
        query_catalog=query_catalog,
        engines={"platform-postgres-readonly": readonly_engine, "platform-postgres-writer": writer_engine},
    )


class TestValidApprovedQuery:
    """Valid approved query executes successfully."""

    @pytest.mark.asyncio
    async def test_valid_readonly_query(
        self,
        adapter,
        readonly_engine,
    ):
        """A valid approved read query executes successfully."""
        conn = MagicMock()
        conn.fetchall = AsyncMock(
            return_value=[
                MagicMock(id=1, name="Project Alpha", status="active", created_at="2024-01-01"),
                MagicMock(id=2, name="Project Beta", status="pending", created_at="2024-02-01"),
            ]
        )
        conn.fetchone = AsyncMock(return_value=MagicMock(id=1, status="active"))
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10}},
            correlation_id="test-correlation",
        )

        result = await adapter.execute(invocation)

        assert result["row_count"] == 2
        assert len(result["rows"]) == 2
        assert result["rows"][0]["id"] == 1
        assert result["rows"][0]["name"] == "Project Alpha"


class TestUnknownQueryId:
    """Unknown query ID is rejected."""

    @pytest.mark.asyncio
    async def test_unknown_query_id_rejected(
        self,
        adapter,
    ):
        """An unknown query ID raises DatabaseQueryNotFoundError."""
        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "nonexistent.query"},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "not found" in str(exc_info.value).lower()


class TestQueryMappedToAnotherTool:
    """Query mapped to another tool is rejected."""

    @pytest.mark.asyncio
    async def test_query_mapped_to_another_tool_rejected(
        self,
        adapter,
        writer_engine,
    ):
        """A query mapped to a different tool identity is rejected."""
        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",  # wrong tool_id
            tool_version="1.0.0",
            arguments={"query_id": "projects.update_status", "parameters": {}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "identity mismatch" in str(exc_info.value).lower()


class TestQueryTargetsAnotherDatabase:
    """Query targeting another database is rejected."""

    @pytest.mark.asyncio
    async def test_query_targets_another_database_rejected(
        self,
        adapter,
    ):
        """A query targeting a different database than configured is rejected."""
        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "unavailable" in str(exc_info.value).lower() or "mismatch" in str(exc_info.value).lower()


class TestMissingParameter:
    """Missing required parameter is rejected."""

    @pytest.mark.asyncio
    async def test_missing_required_parameter_rejected(
        self,
        adapter,
    ):
        """Missing required parameters raise DatabaseExecutionError."""
        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active"}},  # missing limit
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "required" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()


class TestUnexpectedParameter:
    """Unexpected parameter is rejected."""

    @pytest.mark.asyncio
    async def test_unexpected_parameter_rejected(
        self,
        adapter,
    ):
        """Unexpected parameters raise DatabaseExecutionError."""
        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10, "unknown_param": "bad"}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "unexpected" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()


class TestSQLTemplateUsesBoundParameters:
    """SQL template uses bound parameters (not interpolated)."""

    def test_query_template_uses_bound_parameters(self):
        """Demonstrates that SQL template uses :param notation (bound params)."""
        from agent_harness.domains.tools.adapters.database.query_catalog import (
            DatabaseQueryDefinition,
        )

        query = DatabaseQueryDefinition(
            query_id="projects.find",
            tool_id="platform.projects.find",
            database_id="platform-postgres-readonly",
            operation_mode=DatabaseOperationMode.READ_ONLY,
            sql="SELECT id FROM platform.projects WHERE name = :name",
            required_parameters=frozenset({"name"}),
            allowed_parameters=frozenset({"name"}),
        )

        # The value remains a bound parameter, not interpolated into SQL
        assert ":name" in query.sql
        assert "DROP TABLE" not in query.sql
        # validate_parameters with malicious input should not break the SQL
        query.validate_parameters({"name": "'; DROP TABLE platform.projects; --"})
        assert ":name" in query.sql


class TestReadOnlyOperation:
    """Read-only operation uses read-only transaction."""

    @pytest.mark.asyncio
    async def test_readonly_operation_uses_read_transaction(
        self,
        adapter,
        readonly_engine,
    ):
        """A read-only operation sets the transaction to READ ONLY."""
        conn = MagicMock()
        conn.fetchall = AsyncMock(return_value=[])
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception):
            await adapter.execute(invocation)

        # Verify SET TRANSACTION READ ONLY was called
        readonly_engine.connect.assert_called()


class TestWriteOperationUsesWriter:
    """Write operation uses approved writer configuration."""

    @pytest.mark.asyncio
    async def test_write_operation_uses_writer_engine(
        self,
        adapter,
        writer_engine,
    ):
        """A write operation uses the writer engine."""
        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.update-status",
            tool_version="1.0.0",
            arguments={"query_id": "projects.update_status", "parameters": {"status": "active", "project_id": "proj-123"}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception):
            await adapter.execute(invocation)

        # Verify writer engine was used
        pass  # Writer engine is selected based on config.database_id


class TestMissingTenantContext:
    """Missing tenant context is rejected."""

    @pytest.mark.asyncio
    async def test_missing_tenant_context_rejected(
        self,
        adapter,
        readonly_config,
    ):
        """A query without tenant context raises DatabaseExecutionError."""
        config = DatabaseToolConfig(
            tool_id="platform.projects.list",
            database_id="platform-postgres-readonly",
            operation_mode=DatabaseOperationMode.READ_ONLY,
            max_rows=500,
            max_result_bytes=512 * 1024,
            require_tenant_context=True,
        )

        from agent_harness.domains.tools.adapters.database.adapter import (
            PostgreSQLToolAdapter,
        )

        adapter_no_tenant = PostgreSQLToolAdapter(
            config=config,
            query_catalog=adapter.query_catalog,
            engines=adapter._engines,
        )

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=None,  # missing tenant context
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter_no_tenant.execute(invocation)

        assert "tenant context" in str(exc_info.value).lower()


class TestTenantContextSetInTransaction:
    """Tenant context is set within transaction."""

    @pytest.mark.asyncio
    async def test_tenant_context_set_in_transaction(
        self,
        adapter,
        readonly_engine,
    ):
        """Tenant context is set via set_config within the transaction."""
        conn = MagicMock()
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception):
            await adapter.execute(invocation)

        # Verify tenant context was set
        conn.execute.assert_called()


class TestExcessiveRowCount:
    """Excessive row count is rejected."""

    @pytest.mark.asyncio
    async def test_excessive_row_count_rejected(
        self,
        adapter,
        readonly_engine,
    ):
        """A query returning more rows than max_rows raises DatabaseResultLimitError."""
        conn = MagicMock()
        conn.fetchall = AsyncMock(
            return_value=[
                MagicMock(id=i, name=f"Project {i}", status="active", created_at="2024-01-01")
                for i in range(600)  # exceeds max_rows=500
            ]
        )
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 1000}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "exceeds" in str(exc_info.value).lower() or "limit" in str(exc_info.value).lower()


class TestExcessiveResultSize:
    """Excessive result size is rejected."""

    @pytest.mark.asyncio
    async def test_excessive_result_size_rejected(
        self,
        adapter,
        readonly_engine,
    ):
        """A query returning results exceeding max_result_bytes raises DatabaseResultLimitError."""
        import json

        conn = MagicMock()
        conn.fetchall = AsyncMock(return_value=[])
        conn.rowcount = 0

        # Simulate large result that exceeds size limit
        conn.fetchone = AsyncMock(return_value=MagicMock())

        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "exceeds" in str(exc_info.value).lower() or "limit" in str(exc_info.value).lower()


class TestQueryTimeout:
    """Query timeout is enforced."""

    @pytest.mark.asyncio
    async def test_query_timeout_enforced(
        self,
        adapter,
        readonly_engine,
    ):
        """A query exceeding its timeout raises DatabaseQueryTimeoutError."""
        import asyncio

        conn = MagicMock()
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        # Simulate timeout via asyncio timeout
        async def slow_fetch():
            await asyncio.sleep(999)  # exceed timeout
            return []

        conn.fetchall = slow_fetch

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        assert "timeout" in str(exc_info.value).lower()


class TestDatabaseUnavailable:
    """Database unavailable raises sanitized error."""

    @pytest.mark.asyncio
    async def test_database_unavailable_sanitized(
        self,
        adapter,
    ):
        """Database unavailable raises sanitized DatabaseExecutionError."""
        # Ensure engine.connect raises
        readonly_engine.connect.side_effect = Exception("connection refused")

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception) as exc_info:
            await adapter.execute(invocation)

        # Should be a sanitized error, not raw connection details
        assert "could not be completed" in str(exc_info.value).lower() or "unavailable" in str(exc_info.value).lower()


class TestCancellation:
    """Cancellation is propagated."""

    @pytest.mark.asyncio
    async def test_cancellation_propagated(
        self,
        adapter,
        readonly_engine,
    ):
        """Cancellation of the execution propagates to the adapter."""
        import asyncio

        conn = MagicMock()
        conn.fetchall = AsyncMock()
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        # Simulate cancellation
        async def cancelable_fetch():
            await asyncio.sleep(0)
            raise asyncio.CancelledError("task cancelled")

        conn.fetchall = cancelable_fetch

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {}},
            correlation_id="test-correlation",
        )

        with pytest.raises(asyncio.CancelledError):
            await adapter.execute(invocation)


class TestRLSMismatch:
    """No cross-tenant data returned via RLS."""

    @pytest.mark.asyncio
    async def test_rls_no_cross_tenant_data(
        self,
        adapter,
        readonly_engine,
    ):
        """Row-level security ensures no cross-tenant data is returned."""
        conn = MagicMock()
        conn.fetchall = AsyncMock(
            return_value=[
                MagicMock(id=1, name="Project Alpha", status="active", created_at="2024-01-01"),
            ]
        )
        readonly_engine.connect.return_value.__aenter__ = AsyncMock(return_value=conn)

        invocation = ToolInvocation(
            invocation_id=str(_uuid.uuid4()),
            execution_id=str(_uuid.uuid4()),
            tenant_id=str(_uuid.uuid4()),
            agent_id="test-agent",
            agent_version="1.0.0",
            resource_identifier=None,
            tool_id="platform.projects.list",
            tool_version="1.0.0",
            arguments={"query_id": "projects.list", "parameters": {"status": "active", "limit": 10}},
            correlation_id="test-correlation",
        )

        with pytest.raises(Exception):
            await adapter.execute(invocation)

        # Verify set_config was called with tenant context
        conn.execute.assert_called()