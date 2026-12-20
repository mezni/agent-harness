from uuid import UUID, uuid4

from agent_harness.domains.tools.enums import ToolStatus
from agent_harness.domains.tools.models import ToolDefinition
from agent_harness.domains.tools.adapters.github.config import GitHubToolConfig
from agent_harness.domains.tools.adapters.github.adapter import GitHubToolAdapter
from agent_harness.domains.tools.adapters.gitlab.config import GitLabToolConfig
from agent_harness.domains.tools.adapters.gitlab.adapter import GitLabToolAdapter
from agent_harness.domains.tools.adapters.registry import InMemoryToolAdapterRegistry


class _GitHubCredentialResolver:
    """Concrete implementation of GitHubCredentialResolver for registration."""

    async def resolve_token(
        self,
        *,
        tenant_id: str,
        credential_reference: str,
    ) -> str:
        # In production, this would resolve from a secrets manager
        return f"token-for-{credential_reference}"


class _GitLabCredentialResolver:
    """Concrete implementation of GitLabCredentialResolver for registration."""

    async def resolve_token(
        self,
        *,
        tenant_id: str,
        credential_reference: str,
    ) -> str:
        # In production, this would resolve from a secrets manager
        return f"token-for-{credential_reference}"


def create_github_tool_definition() -> ToolDefinition:
    """Create a GitHub tool definition."""
    tool_id = "github_repository"
    github_config = GitHubToolConfig(
        tool_id=tool_id,
        credential_reference="github_credential_reference",
        allowed_repositories=frozenset({"org/project-a", "org/project-b"}),
    )

    return ToolDefinition(
        id=tool_id,
        name="GitHub Repository Tool",
        version="1.0.0",
        description="Tool for interacting with GitHub repositories",
        tool_type="github",
        operation_type="read",  # default operation type
        risk_level="low",
        status=ToolStatus.ACTIVE,
        input_schema={},
        output_schema={},
        requires_approval=False,
        timeout_seconds=30,
        max_output_bytes=1_048_576,
    )


def create_gitlab_tool_definition() -> ToolDefinition:
    """Create a GitLab tool definition."""
    tool_id = "gitlab_repository"
    gitlab_config = GitLabToolConfig(
        tool_id=tool_id,
        credential_reference="gitlab_credential_reference",
        allowed_repositories=frozenset({"group/project-b"}),
    )

    return ToolDefinition(
        id=tool_id,
        name="GitLab Repository Tool",
        version="1.0.0",
        description="Tool for interacting with GitLab repositories",
        tool_type="gitlab",
        operation_type="read",  # default operation type
        risk_level="low",
        status=ToolStatus.ACTIVE,
        input_schema={},
        output_schema={},
        requires_approval=False,
        timeout_seconds=30,
        max_output_bytes=1_048_576,
    )


def register_adapters(registry: InMemoryToolAdapterRegistry) -> None:
    """Register GitHub and GitLab adapters against their tool definitions."""

    # Create tool definitions
    github_definition = create_github_tool_definition()
    gitlab_definition = create_gitlab_tool_definition()

    # GitHub adapter registration (example from user wiring)
    github_adapter = GitHubToolAdapter(
        config=GitHubToolConfig(
            tool_id=github_definition.id,
            credential_reference="github_credential_reference",
            allowed_repositories=frozenset({"org/project-a", "org/project-b"}),
        ),
        credential_resolver=_GitHubCredentialResolver(),
    )
    registry.register(
        tool_id=github_definition.id,
        tool_type="GITHUB",
        adapter=github_adapter,
    )

    # GitLab adapter registration (example from user wiring)
    gitlab_adapter = GitLabToolAdapter(
        config=GitLabToolConfig(
            tool_id=gitlab_definition.id,
            credential_reference="gitlab_credential_reference",
            allowed_repositories=frozenset({"group/project-b"}),
        ),
        credential_resolver=_GitLabCredentialResolver(),
    )
    registry.register(
        tool_id=gitlab_definition.id,
        tool_type="GITLAB",
        adapter=gitlab_adapter,
    )


# Example usage when running as main
if __name__ == "__main__":
    registry = InMemoryToolAdapterRegistry()
    register_adapters(registry)
    print("Adapters registered successfully!")
    print(f"Registered adapters: {list(registry._adapters.keys())}")
