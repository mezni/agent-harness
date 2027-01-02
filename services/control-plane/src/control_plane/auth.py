from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Annotated, Any

import httpx
import jwt
from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Principal:
    tenant_id: str
    team: str
    requester_id: str
    roles: frozenset[str]
    auth_mode: str


class EntraAuthConfig:
    def __init__(self) -> None:
        self.tenant_id = os.getenv("ENTRA_TENANT_ID", "").strip()
        self.audience = os.getenv("ENTRA_AUDIENCE", "").strip()
        self.issuer = os.getenv(
            "ENTRA_ISSUER",
            f"https://login.microsoftonline.com/{self.tenant_id}/v2.0"
            if self.tenant_id
            else "",
        ).strip()
        self.jwks_uri = os.getenv(
            "ENTRA_JWKS_URI",
            f"https://login.microsoftonline.com/{self.tenant_id}/discovery/v2.0/keys"
            if self.tenant_id
            else "",
        ).strip()
        self.allow_dev_bearer = os.getenv("ALLOW_DEV_BEARER", "false").lower() == "true"
        self.dev_signing_secret = os.getenv("DEV_JWT_SECRET", "")
        self.jwks_cache_ttl_sec = int(os.getenv("JWKS_CACHE_TTL_SEC", "900"))


class EntraOIDCVerifier:
    def __init__(self, config: EntraAuthConfig | None = None) -> None:
        self.config = config or EntraAuthConfig()
        self._jwks_client: PyJWKClient | None = None
        self._jwks_loaded_at: float = 0.0

    def _get_jwks_client(self) -> PyJWKClient:
        if not self.config.jwks_uri:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    "code": "AUTH_MISCONFIGURED",
                    "message": "ENTRA_JWKS_URI is not set",
                },
            )
        now = time.monotonic()
        if (
            self._jwks_client is None
            or (now - self._jwks_loaded_at) > self.config.jwks_cache_ttl_sec
        ):
            self._jwks_client = PyJWKClient(self.config.jwks_uri)
            self._jwks_loaded_at = now
        return self._jwks_client

    def verify_token(self, token: str) -> Principal:
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "UNAUTHENTICATED", "message": "Missing bearer token"},
            )

        claims: dict[str, Any]
        auth_mode = "entra_oidc"

        try:
            header = jwt.get_unverified_header(token)
            alg = header.get("alg", "")

            if (
                alg == "HS256"
                and self.config.allow_dev_bearer
                and self.config.dev_signing_secret
            ):
                claims = jwt.decode(
                    token,
                    self.config.dev_signing_secret,
                    algorithms=["HS256"],
                    audience=self.config.audience or None,
                    options={"verify_aud": bool(self.config.audience)},
                )
                auth_mode = "dev_hs256"
            else:
                jwks_client = self._get_jwks_client()
                signing_key = jwks_client.get_signing_key_from_jwt(token)
                claims = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=["RS256"],
                    audience=self.config.audience,
                    issuer=self.config.issuer,
                    options={
                        "verify_aud": True,
                        "verify_iss": True,
                        "verify_exp": True,
                    },
                )
        except HTTPException:
            raise
        except (jwt.PyJWTError, httpx.HTTPError, Exception) as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "UNAUTHENTICATED",
                    "message": f"Invalid OIDC token: {exc}",
                },
            ) from exc

        tenant_id = str(claims.get("tid") or "").strip()
        requester_id = str(claims.get("oid") or claims.get("sub") or "").strip()
        team = str(claims.get("harness_team") or claims.get("team") or "app").strip()
        raw_roles = claims.get("roles") or []
        if isinstance(raw_roles, str):
            roles = frozenset([raw_roles])
        else:
            roles = frozenset(str(r) for r in raw_roles if r)

        if not tenant_id or not requester_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "UNAUTHENTICATED",
                    "message": "Token missing tid or oid/sub claims",
                },
            )

        return Principal(
            tenant_id=tenant_id,
            team=team,
            requester_id=requester_id,
            roles=roles,
            auth_mode=auth_mode,
        )


_default_verifier = EntraOIDCVerifier()


def get_current_principal(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)
    ] = None,
    x_tenant_id: Annotated[str | None, Header(alias="X-Tenant-Id")] = None,
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> Principal:
    # Explicitly reject spoofed identity headers rather than silently trusting them.
    if x_tenant_id or x_user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "INVALID_REQUEST",
                "message": "Client-supplied X-Tenant-Id and X-User-Id headers are forbidden",
            },
        )

    verifier: EntraOIDCVerifier = getattr(
        request.app.state, "auth_verifier", _default_verifier
    )
    token = credentials.credentials if credentials else ""
    return verifier.verify_token(token)


def require_role(required_role: str):
    def _dependency(
        principal: Annotated[Principal, Depends(get_current_principal)],
    ) -> Principal:
        if (
            required_role not in principal.roles
            and "harness.admin" not in principal.roles
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "FORBIDDEN_ROLE",
                    "message": f"Missing required role: {required_role}",
                },
            )
        return principal

    return _dependency
