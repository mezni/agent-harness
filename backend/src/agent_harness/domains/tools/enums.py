from enum import StrEnum


class ToolType(StrEnum):
    REST_API = "rest_api"
    DATABASE = "database"
    MCP = "mcp"
    GITHUB = "github"
    GITLAB = "gitlab"
    ENTERPRISE_APPLICATION = "enterprise_application"
    INTERNAL_SERVICE = "internal_service"


class ToolStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    DISABLED = "disabled"
    DEPRECATED = "deprecated"


class ToolRiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AuthorizationEffect(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


class ToolExecutionStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REJECTED = "rejected"
    APPROVAL_REQUIRED = "approval_required"
    TIMED_OUT = "timed_out"
    CANCELLED = "cancelled"


class ToolOperationType(StrEnum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"
