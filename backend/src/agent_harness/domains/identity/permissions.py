from enum import StrEnum


class Permission(StrEnum):
    PLATFORM_MANAGE = "platform:manage"

    TENANT_READ = "tenant:read"
    TENANT_MANAGE = "tenant:manage"

    PROJECT_READ = "project:read"
    PROJECT_CREATE = "project:create"
    PROJECT_UPDATE = "project:update"
    PROJECT_DELETE = "project:delete"

    AGENT_READ = "agent:read"
    AGENT_CREATE = "agent:create"
    AGENT_UPDATE = "agent:update"
    AGENT_EXECUTE = "agent:execute"

    EXECUTION_READ = "execution:read"
    EXECUTION_CANCEL = "execution:cancel"

    GOVERNANCE_READ = "governance:read"
    GOVERNANCE_MANAGE = "governance:manage"
