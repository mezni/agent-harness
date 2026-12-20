
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from pydantic import BaseModel, ConfigDict, SecretStr


class CredentialMaterialType(StrEnum):
    BEARER_TOKEN = "bearer_token"
    API_KEY = "api_key"
    BASIC_AUTH = "basic_auth"


class ResolvedCredential(BaseModel):
    """Short-lived credential material returned by a trusted resolver."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    credential_type: CredentialMaterialType
    secret: SecretStr
    username: str | None = None
    header_name: str | None = None


class CredentialResolver(Protocol):
    """Resolves references using an enterprise secrets provider."""

    async def resolve(
        self,
        *,
        credential_reference: str,
        tenant_id: UUID,
    ) -> ResolvedCredential:
        ...

