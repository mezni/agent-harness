from unittest.mock import Mock

import pytest

from agent_harness.domains.tools.enums import (
    AuthorizationEffect,
    ToolExecutionStatus,
)


@pytest.mark.asyncio
async def test_denied_invocation_never_executes_adapter(
    gateway,
    identity,
    invocation,
    adapter,
    authorization_service,
):
    authorization_service.authorize.return_value = Mock(
        effect=AuthorizationEffect.DENY,
        reason_code="PERMISSION_DENIED",
    )

    result = await gateway.execute(identity, invocation)

    assert result.status == ToolExecutionStatus.REJECTED
    adapter.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_approval_required_never_executes_adapter(
    gateway,
    identity,
    invocation,
    adapter,
    authorization_service,
):
    authorization_service.authorize.return_value = Mock(
        effect=AuthorizationEffect.REQUIRE_APPROVAL,
        reason_code="APPROVAL_REQUIRED",
    )

    result = await gateway.execute(identity, invocation)

    assert result.status == ToolExecutionStatus.APPROVAL_REQUIRED
    adapter.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_authorized_invocation_executes_adapter(
    gateway,
    identity,
    invocation,
    adapter,
    authorization_service,
):
    authorization_service.authorize.return_value = Mock(
        effect=AuthorizationEffect.ALLOW,
        reason_code=None,
    )
    adapter.execute.return_value = {"result": "success"}

    result = await gateway.execute(identity, invocation)

    assert result.status == ToolExecutionStatus.SUCCEEDED
    assert result.output == {"result": "success"}
    adapter.execute.assert_awaited_once_with(invocation)


@pytest.mark.asyncio
async def test_invalid_input_never_executes_adapter(
    gateway,
    identity,
    invalid_invocation,
    adapter,
):
    result = await gateway.execute(identity, invalid_invocation)

    assert result.status == ToolExecutionStatus.REJECTED
    adapter.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_adapter_timeout_returns_timed_out(
    gateway,
    identity,
    invocation,
    adapter,
    authorization_service,
):
    authorization_service.authorize.return_value = Mock(
        effect=AuthorizationEffect.ALLOW,
        reason_code=None,
    )

    async def slow_execution(_invocation):
        import asyncio

        await asyncio.sleep(10)
        return {"result": "success"}

    adapter.execute.side_effect = slow_execution

    result = await gateway.execute(identity, invocation)

    assert result.status == ToolExecutionStatus.TIMED_OUT


@pytest.mark.asyncio
async def test_invalid_output_is_not_returned_to_agent(
    gateway,
    identity,
    invocation,
    adapter,
    authorization_service,
):
    authorization_service.authorize.return_value = Mock(
        effect=AuthorizationEffect.ALLOW,
        reason_code=None,
    )
    adapter.execute.return_value = {"unexpected": "field"}

    result = await gateway.execute(identity, invocation)

    assert result.status == ToolExecutionStatus.FAILED
    assert result.output is None


@pytest.mark.asyncio
async def test_authorization_failure_is_fail_closed(
    gateway,
    identity,
    invocation,
    adapter,
    authorization_service,
):
    authorization_service.authorize.side_effect = RuntimeError("Authorization service unavailable")

    result = await gateway.execute(identity, invocation)

    assert result.status == ToolExecutionStatus.REJECTED
    adapter.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_audit_event_is_recorded(
    gateway,
    identity,
    invocation,
    audit_recorder,
    authorization_service,
    adapter,
):
    authorization_service.authorize.return_value = Mock(
        effect=AuthorizationEffect.ALLOW,
        reason_code=None,
    )
    adapter.execute.return_value = {"result": "success"}

    await gateway.execute(identity, invocation)

    audit_recorder.record.assert_awaited_once()
