from collections.abc import Sequence

from agent_harness.domains.tools.contracts import (
    ToolAuthorizationService,
    ToolIdentity,
    ToolPermissionRepository,
)
from agent_harness.domains.tools.enums import (
    AuthorizationEffect,
    ToolRiskLevel,
    ToolStatus,
)
from agent_harness.domains.tools.models import (
    ToolAuthorizationDecision,
    ToolDefinition,
    ToolInvocation,
)
from agent_harness.domains.tools.policies import ToolPermission


class DefaultToolAuthorizationService(ToolAuthorizationService):
    """
    Default-deny authorization implementation.

    Only trusted platform permission records can grant access.
    Agent definitions are never treated as permission grants.
    """

    def __init__(
        self,
        permission_repository: ToolPermissionRepository,
    ) -> None:
        self._permission_repository = permission_repository

    async def authorize(
        self,
        *,
        identity: ToolIdentity,
        invocation: ToolInvocation,
        definition: ToolDefinition,
    ) -> ToolAuthorizationDecision:

        if not identity.subject_id:
            return self._deny(
                "IDENTITY_INVALID",
                "A valid execution identity is required.",
            )

        if identity.tenant_id != invocation.tenant_id:
            return self._deny(
                "TENANT_MISMATCH",
                "The invocation tenant does not match the trusted identity.",
            )

        if definition.status != ToolStatus.ACTIVE:
            return self._deny(
                "TOOL_NOT_ACTIVE",
                "The requested tool version is not active.",
            )

        if invocation.tool_id != definition.id or invocation.tool_version != definition.version:
            return self._deny(
                "TOOL_DEFINITION_MISMATCH",
                "The invocation does not match the registered tool definition.",
            )

        permissions = await self._permission_repository.find_permissions(
            tenant_id=identity.tenant_id,
            subject_id=identity.subject_id,
            tool_id=definition.id,
            agent_id=invocation.agent_id,
        )

        matching_permission = self._find_matching_permission(
            permissions=permissions,
            identity=identity,
            invocation=invocation,
            definition=definition,
        )

        if matching_permission is None:
            return self._deny(
                "PERMISSION_NOT_GRANTED",
                "No applicable platform permission grants this operation.",
            )

        approval_required = definition.requires_approval or definition.risk_level in (
            ToolRiskLevel.HIGH,
            ToolRiskLevel.CRITICAL,
        )

        if approval_required:
            return ToolAuthorizationDecision(
                effect=AuthorizationEffect.REQUIRE_APPROVAL,
                policy_id="default-tool-risk-policy",
                policy_version="1.0.0",
                reason_code="HUMAN_APPROVAL_REQUIRED",
                reason=("The operation requires an approved human decision before execution."),
            )

        return ToolAuthorizationDecision(
            effect=AuthorizationEffect.ALLOW,
            policy_id="default-tool-authorization-policy",
            policy_version="1.0.0",
            reason_code="PERMISSION_GRANTED",
            reason="A matching platform permission grants this operation.",
        )

    def _find_matching_permission(
        self,
        *,
        permissions: Sequence[ToolPermission],
        identity: ToolIdentity,
        invocation: ToolInvocation,
        definition: ToolDefinition,
    ) -> ToolPermission | None:

        for permission in permissions:
            if not permission.enabled:
                continue

            if permission.tenant_id != identity.tenant_id:
                continue

            if permission.subject_id != identity.subject_id:
                continue

            if permission.tool_id != definition.id:
                continue

            if permission.agent_id is not None and permission.agent_id != invocation.agent_id:
                continue

            if definition.operation_type not in permission.allowed_operations:
                continue

            operation_name = invocation.arguments.get("operation")
            if operation_name not in permission.allowed_action_names:
                continue

            if not self._resource_matches(
                permission.resource_scope,
                invocation.resource_identifier,
            ):
                continue

            return permission

        return None

    @staticmethod
    def _resource_matches(
        granted_scope: str | None,
        requested_resource: str | None,
    ) -> bool:
        """
        Resource scope semantics:

        None scope: only matches requests without a resource identifier.
        Exact scope: matches exactly one resource.
        Scope ending in '/': matches descendants within that namespace.
        """

        if granted_scope is None:
            return requested_resource is None

        if requested_resource is None:
            return False

        if granted_scope.endswith("/"):
            return requested_resource.startswith(granted_scope)

        return requested_resource == granted_scope

    @staticmethod
    def _deny(
        reason_code: str,
        reason: str,
    ) -> ToolAuthorizationDecision:
        return ToolAuthorizationDecision(
            effect=AuthorizationEffect.DENY,
            policy_id="default-tool-authorization-policy",
            policy_version="1.0.0",
            reason_code=reason_code,
            reason=reason,
        )
