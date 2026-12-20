from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class IdentityType(StrEnum):
    HUMAN = "human"
    SERVICE = "service"
    AGENT = "agent"
    EXECUTION = "execution"


@dataclass(frozen=True, slots=True)
class IdentityContext:
    subject_id: str
    identity_type: IdentityType

    tenant_id: UUID | None = None

    email: str | None = None
    display_name: str | None = None

    roles: frozenset[str] = frozenset()
    scopes: frozenset[str] = frozenset()

    issuer: str | None = None
    authentication_method: str = "oidc"
