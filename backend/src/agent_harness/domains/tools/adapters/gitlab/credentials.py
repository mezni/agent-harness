from typing import Protocol


class GitLabCredentialResolver(Protocol):
    async def resolve_token(
        self,
        *,
        tenant_id: str,
        credential_reference: str,
    ) -> str:
        ...
