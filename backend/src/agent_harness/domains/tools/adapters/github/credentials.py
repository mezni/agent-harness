from typing import Protocol


class GitHubCredentialResolver(Protocol):
    async def resolve_token(
        self,
        *,
        tenant_id: str,
        credential_reference: str,
    ) -> str:
        """
        Resolve a GitHub token from the platform secret store.

        The credential reference is trusted adapter configuration,
        not agent-supplied input.
        """
        ...
