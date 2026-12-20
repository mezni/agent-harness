from dataclasses import dataclass


@dataclass(frozen=True)
class GitHubToolConfig:
    tool_id: str
    credential_reference: str
    allowed_repositories: frozenset[str]

    timeout_seconds: float = 15.0
    max_response_bytes: int = 1_000_000

    api_base_url: str = "https://api.github.com"
