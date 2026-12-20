from dataclasses import dataclass
from uuid import UUID

from agent_harness.domains.identity.identity_context import IdentityContext
from agent_harness.domains.identity.permissions import Permission
from agent_harness.domains.identity.roles import ROLE_PERMISSIONS


@dataclass(frozen=True, slots=True)
class AuthorizationResource:
    resource_type: str
    resource_id: UUID | None = None
    tenant_id: UUID | None = None
    project_id: UUID | None = None


class AuthorizationService:
    def has_permission(
        self,
        identity: IdentityContext,
        permission: Permission,
    ) -> bool:
        for role in identity.roles:
            if permission in ROLE_PERMISSIONS.get(role, frozenset()):
                return True

        return False

    def authorize(
        self,
        identity: IdentityContext,
        permission: Permission,
        resource: AuthorizationResource | None = None,
    ) -> None:
        if not self.has_permission(identity, permission):
            raise PermissionError("Permission denied")

        if resource is None:
            return

        if resource.tenant_id is not None and identity.tenant_id != resource.tenant_id:
            raise PermissionError("Tenant access denied")
