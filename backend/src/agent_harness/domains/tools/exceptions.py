class ToolDomainError(Exception):
    """Base exception for tool domain failures."""


class ToolNotFoundError(ToolDomainError):
    """Raised when a requested tool cannot be found."""


class ToolAlreadyRegisteredError(ToolDomainError):
    """Raised when a tool version is registered more than once."""


class ToolDefinitionValidationError(ToolDomainError):
    """Raised when a tool definition is invalid."""


class ToolNotActiveError(ToolDomainError):
    """Raised when a tool is not available for execution."""


class ToolAuthorizationError(ToolDomainError):
    """Raised when a tool operation is not authorized."""


class ToolApprovalRequiredError(ToolDomainError):
    """Raised when human approval is required."""


class ToolInputValidationError(ToolDomainError):
    """Raised when tool input does not match its schema."""


class ToolOutputValidationError(ToolDomainError):
    """Raised when tool output does not match its schema."""


class ToolExecutionError(ToolDomainError):
    """Raised when tool execution fails."""


class ToolExecutionTimeoutError(ToolExecutionError):
    """Raised when tool execution exceeds its allowed duration."""


class ToolRegistryError(ToolDomainError):
    """Base exception for tool registry failures."""


class ToolVersionNotFoundError(ToolNotFoundError):
    """Raised when a specific tool version cannot be found."""


class ToolRegistryConflictError(ToolRegistryError):
    """Raised when a registry operation conflicts with existing state."""


class ToolRegistryUnavailableError(ToolRegistryError):
    """Raised when registry data cannot be accessed."""

