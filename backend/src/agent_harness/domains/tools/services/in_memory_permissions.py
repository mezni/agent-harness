from collections.abc import Sequence
from uuid import UUID

from agent_harness.domains.tools.policies import ToolPermission


class InMemoryToolPermissionRepository:
    """
    Local development and testing implementation.

    Production permission grants must be stored and managed
    by the platform's persistent authorization infrastructure.
    """

    def __init__(
        self,
        permissions: Sequence[ToolPermission] = (),
    ) -> None:
        self._permissions = list(permissions)

    async def find_permissions(
        self,
        *,
        tenant_id: UUID,
        subject_id: str,
        tool_id: str,
        agent_id: str,
    ) -> Sequence[ToolPermission]:

        return tuple(
            permission
            for permission in self._permissions
            if permission.tenant_id == tenant_id
            and permission.subject_id == subject_id
            and permission.tool_id == tool_id
            and (permission.agent_id is None or permission.agent_id == agent_id)
        )

    async def add(
        self,
        permission: ToolPermission,
    ) -> None:
        self._permissions.append(permission)
