from enum import StrEnum

from agent_harness.domains.identity.permissions import Permission

ROLE_PERMISSIONS: dict[str, frozenset[Permission]] = {
    "platform_admin": frozenset(Permission),
    "tenant_admin": frozenset(
        {
            Permission.TENANT_READ,
            Permission.TENANT_MANAGE,
            Permission.PROJECT_READ,
            Permission.PROJECT_CREATE,
            Permission.PROJECT_UPDATE,
            Permission.PROJECT_DELETE,
            Permission.AGENT_READ,
            Permission.AGENT_CREATE,
            Permission.AGENT_UPDATE,
            Permission.AGENT_EXECUTE,
            Permission.EXECUTION_READ,
            Permission.EXECUTION_CANCEL,
            Permission.GOVERNANCE_READ,
            Permission.GOVERNANCE_MANAGE,
        }
    ),
    "project_admin": frozenset(
        {
            Permission.PROJECT_READ,
            Permission.PROJECT_UPDATE,
            Permission.AGENT_READ,
            Permission.AGENT_CREATE,
            Permission.AGENT_UPDATE,
            Permission.AGENT_EXECUTE,
            Permission.EXECUTION_READ,
            Permission.EXECUTION_CANCEL,
        }
    ),
    "architect": frozenset(
        {
            Permission.PROJECT_READ,
            Permission.AGENT_READ,
            Permission.AGENT_CREATE,
            Permission.AGENT_UPDATE,
            Permission.AGENT_EXECUTE,
            Permission.EXECUTION_READ,
            Permission.GOVERNANCE_READ,
        }
    ),
    "developer": frozenset(
        {
            Permission.PROJECT_READ,
            Permission.AGENT_READ,
            Permission.AGENT_EXECUTE,
            Permission.EXECUTION_READ,
        }
    ),
    "reviewer": frozenset(
        {
            Permission.PROJECT_READ,
            Permission.AGENT_READ,
            Permission.EXECUTION_READ,
            Permission.GOVERNANCE_READ,
        }
    ),
    "viewer": frozenset(
        {
            Permission.PROJECT_READ,
            Permission.AGENT_READ,
            Permission.EXECUTION_READ,
        }
    ),
}


class PlatformRole(StrEnum):
    PLATFORM_ADMIN = "platform_admin"
    TENANT_ADMIN = "tenant_admin"
    PROJECT_ADMIN = "project_admin"
    ARCHITECT = "architect"
    DEVELOPER = "developer"
    REVIEWER = "reviewer"
    VIEWER = "viewer"
