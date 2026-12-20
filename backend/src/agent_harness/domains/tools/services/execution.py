from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from time import perf_counter
from typing import Any

from agent_harness.domains.tools.audit import (
    ToolAuditRecorder,
    ToolExecutionAuditEvent,
)
from agent_harness.domains.tools.contracts import (
    ToolAdapterRegistry,
    ToolAuthorizationService,
    ToolIdentity,
    ToolRegistry,
)
from agent_harness.domains.tools.enums import (
    AuthorizationEffect,
    ToolExecutionStatus,
    ToolStatus,
)
from agent_harness.domains.tools.models import (
    ToolAuthorizationDecision,
    ToolDefinition,
    ToolExecutionResult,
    ToolInvocation,
)
from agent_harness.domains.tools.validation import ToolPayloadValidator

logger = logging.getLogger(__name__)


class ToolExecutionGatewayService:
    def __init__(
        self,
        registry: ToolRegistry,
        authorization_service: ToolAuthorizationService,
        adapter_registry: ToolAdapterRegistry,
        audit_recorder: ToolAuditRecorder,
        payload_validator: ToolPayloadValidator,
    ) -> None:
        self._registry = registry
        self._authorization = authorization_service
        self._adapters = adapter_registry
        self._audit = audit_recorder
        self._payload_validator = payload_validator

    async def execute(
        self,
        identity: ToolIdentity,
        invocation: ToolInvocation,
    ) -> ToolExecutionResult:
        started_at = datetime.now(UTC)
        start_counter = perf_counter()

        definition: ToolDefinition | None = None
        decision: ToolAuthorizationDecision | None = None

        try:
            # 1. Resolve the exact registered tool version.
            definition = await self._registry.get(
                invocation.tool_id,
                invocation.tool_version,
            )

            # 2. Validate tool lifecycle.
            if definition.status != ToolStatus.ACTIVE:
                return await self._finish(
                    identity=identity,
                    invocation=invocation,
                    definition=definition,
                    decision_effect=AuthorizationEffect.DENY,
                    status=ToolExecutionStatus.REJECTED,
                    reason_code="TOOL_NOT_ACTIVE",
                    message="The requested tool is not available.",
                    started_at=started_at,
                    start_counter=start_counter,
                )

            # 3. Validate input using the injected payload validator.
            input_validation = self._payload_validator.validate_input(
                definition,
                invocation.arguments,
            )

            if not input_validation.valid:
                return await self._finish(
                    identity=identity,
                    invocation=invocation,
                    definition=definition,
                    decision_effect=AuthorizationEffect.DENY,
                    status=ToolExecutionStatus.REJECTED,
                    reason_code=input_validation.error_code,
                    message="The tool input failed validation.",
                    started_at=started_at,
                    start_counter=start_counter,
                )

            # 4. Authorize the exact invocation.
            decision = await self._authorization.authorize(
                identity=identity,
                invocation=invocation,
                definition=definition,
            )
            effect = decision.effect

            if effect == AuthorizationEffect.DENY:
                return await self._finish(
                    identity=identity,
                    invocation=invocation,
                    definition=definition,
                    decision_effect=effect,
                    status=ToolExecutionStatus.REJECTED,
                    reason_code=decision.reason_code,
                    message="The requested tool operation is not authorized.",
                    started_at=started_at,
                    start_counter=start_counter,
                )

            if effect == AuthorizationEffect.REQUIRE_APPROVAL:
                return await self._finish(
                    identity=identity,
                    invocation=invocation,
                    definition=definition,
                    decision_effect=effect,
                    status=ToolExecutionStatus.APPROVAL_REQUIRED,
                    reason_code=decision.reason_code,
                    message="This operation requires approval before execution.",
                    started_at=started_at,
                    start_counter=start_counter,
                )

            # 5. Resolve adapter only after ALLOW.
            adapter = self._adapters.get(
                tool_id=invocation.tool_id,
                tool_type=definition.tool_type.value,
            )

            # 6. Execute with the tool's configured timeout.
            try:
                async with asyncio.timeout(definition.timeout_seconds):
                    output = await adapter.execute(invocation)
            except TimeoutError:
                return await self._finish(
                    identity=identity,
                    invocation=invocation,
                    definition=definition,
                    decision_effect=effect,
                    status=ToolExecutionStatus.TIMED_OUT,
                    reason_code="TOOL_EXECUTION_TIMEOUT",
                    message="The tool execution exceeded its time limit.",
                    started_at=started_at,
                    start_counter=start_counter,
                )

            # 7. Validate output using the injected payload validator.
            output_validation = self._payload_validator.validate_output(
                definition,
                output,
            )

            if not output_validation.valid:
                return await self._finish(
                    identity=identity,
                    invocation=invocation,
                    definition=definition,
                    decision_effect=decision.effect,
                    status=ToolExecutionStatus.FAILED,
                    reason_code=output_validation.error_code,
                    message="The tool response failed validation.",
                    started_at=started_at,
                    start_counter=start_counter,
                )

            return await self._finish(
                identity=identity,
                invocation=invocation,
                definition=definition,
                decision_effect=decision.effect,
                status=ToolExecutionStatus.SUCCEEDED,
                output=output,
                started_at=started_at,
                start_counter=start_counter,
            )

        except asyncio.CancelledError:
            # Preserve cancellation semantics. Never turn cancellation
            # into a successful or ordinary failed execution.
            raise

        except Exception:
            # Do not return provider exception details to the agent.
            logger.exception(
                "Tool execution gateway failed",
                extra={
                    "invocation_id": str(invocation.invocation_id),
                    "execution_id": str(invocation.execution_id),
                    "tool_id": invocation.tool_id,
                    "tenant_id": str(invocation.tenant_id),
                },
            )

            return await self._finish(
                identity=identity,
                invocation=invocation,
                definition=definition,
                decision_effect=(
                    decision.effect if decision is not None else AuthorizationEffect.DENY
                ),
                status=(
                    ToolExecutionStatus.REJECTED if decision is None else ToolExecutionStatus.FAILED
                ),
                reason_code=(
                    "AUTHORIZATION_OR_REGISTRY_UNAVAILABLE"
                    if decision is None
                    else "TOOL_EXECUTION_FAILED"
                ),
                message="The tool operation could not be completed.",
                started_at=started_at,
                start_counter=start_counter,
            )

    async def _finish(
        self,
        *,
        identity: ToolIdentity,
        invocation: ToolInvocation,
        definition: ToolDefinition | None,
        decision_effect: AuthorizationEffect,
        status: ToolExecutionStatus,
        started_at: datetime,
        start_counter: float,
        output: dict[str, Any] | None = None,
        reason_code: str | None = None,
        message: str | None = None,
    ) -> ToolExecutionResult:
        completed_at = datetime.now(UTC)
        duration_ms = max(
            0,
            int((perf_counter() - start_counter) * 1000),
        )

        tool_version = definition.version if definition is not None else invocation.tool_version

        result = ToolExecutionResult(
            invocation_id=invocation.invocation_id,
            execution_id=invocation.execution_id,
            tool_id=invocation.tool_id,
            tool_version=invocation.tool_version,
            status=status,
            output=output,
            error_code=reason_code,
            message=message,
            started_at=started_at,
            completed_at=completed_at,
            duration_ms=duration_ms,
        )

        event = ToolExecutionAuditEvent(
            invocation_id=invocation.invocation_id,
            execution_id=invocation.execution_id,
            tenant_id=invocation.tenant_id,
            subject_id=identity.subject_id,
            tool_id=invocation.tool_id,
            tool_version=tool_version,
            authorization_effect=decision_effect.value,
            status=status.value,
            reason_code=reason_code,
            correlation_id=invocation.correlation_id,
            duration_ms=duration_ms,
            occurred_at=completed_at,
        )

        await self._audit.record(event)

        return result
