
from enum import StrEnum
from typing import Annotated
from uuid import UUID
from urllib.parse import unquote, urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)


class EnterpriseAuthType(StrEnum):
    NONE = "none"
    BEARER = "bearer"
    API_KEY_HEADER = "api_key_header"
    BASIC = "basic"


class EnterpriseHttpMethod(StrEnum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class EnterpriseConnectionConfig(BaseModel):
    """Trusted configuration for an enterprise application connection."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    connection_id: str = Field(min_length=1, max_length=128)
    tenant_id: UUID
    provider_type: str = Field(min_length=1, max_length=100)

    base_url: str
    allowed_hosts: frozenset[str] = Field(min_length=1)

    auth_type: EnterpriseAuthType = EnterpriseAuthType.NONE
    credential_reference: str | None = None

    timeout_seconds: Annotated[int, Field(ge=1, le=120)] = 30
    max_response_bytes: Annotated[int, Field(ge=1, le=10_000_000)] = (
        1_000_000
    )

    verify_tls: bool = True
    allow_redirects: bool = False

    @field_validator("base_url")
    @classmethod
    def validate_base_url(cls, value: str) -> str:
        parsed = urlsplit(value)

        if parsed.scheme != "https":
            raise ValueError("Enterprise endpoints must use HTTPS")

        if not parsed.hostname:
            raise ValueError("Enterprise endpoint must contain a hostname")

        if parsed.username or parsed.password:
            raise ValueError("URL-embedded credentials are prohibited")

        if parsed.query or parsed.fragment:
            raise ValueError("Base URL cannot contain a query or fragment")

        if parsed.port not in (None, 443):
            raise ValueError("Only the standard HTTPS port is permitted")

        return value.rstrip("/")

    @field_validator("allowed_hosts")
    @classmethod
    def normalize_allowed_hosts(
        cls,
        hosts: frozenset[str],
    ) -> frozenset[str]:
        normalized = frozenset(host.lower().rstrip(".") for host in hosts)

        if any(
            not host
            or "/" in host
            or ":" in host
            or "@" in host
            or host.startswith("*")
            for host in normalized
        ):
            raise ValueError("Allowed hosts must contain hostnames only, wildcards are not permitted")

        return normalized

    @model_validator(mode="after")
    def validate_connection(self):
        hostname = urlsplit(self.base_url).hostname

        if hostname is None or hostname.lower().rstrip(".") not in self.allowed_hosts:
            raise ValueError("Base URL hostname is not allowlisted")

        if self.auth_type != EnterpriseAuthType.NONE:
            if not self.credential_reference:
                raise ValueError(
                    "Credential reference is required for authenticated connections"
                )

        return self


class EnterpriseOperationConfig(BaseModel):
    """Trusted mapping between a registered tool and an HTTP operation."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    operation_id: str = Field(min_length=1, max_length=128)
    method: EnterpriseHttpMethod
    path_template: str = Field(min_length=1, max_length=2048)

    input_schema: dict
    output_schema: dict

    idempotent: bool = False
    retryable: bool = False

    @field_validator("path_template")
    @classmethod
    def validate_path_template(cls, value: str) -> str:
        if value.startswith("//") or "://" in value:
            raise ValueError("Operation path must be relative")

        if value.startswith("/"):
            raise ValueError("Operation path must not start with '/'")

        if "?" in value or "#" in value:
            raise ValueError("Query strings and fragments are not allowed")

        decoded = unquote(value)
        if "\\" in decoded or "\x00" in decoded:
            raise ValueError("Invalid path characters")

        if any(segment in {".", ".."} for segment in decoded.split("/")):
            raise ValueError("Path traversal is prohibited")

        return value

