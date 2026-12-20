from dataclasses import dataclass


@dataclass(frozen=True)
class GitLabToolConfig:
    tool_id: str
    credential_reference: str
    allowed_repositories: frozenset[str]

    timeout_seconds: float = 15.0
    max_response_bytes: int = 1_000_000

    api_base_url: str = "https://gitlab.com/api/v4"
