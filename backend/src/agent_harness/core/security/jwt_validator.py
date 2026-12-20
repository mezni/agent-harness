import asyncio
from typing import Any

import jwt
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientError

from agent_harness.core.config import get_settings
from agent_harness.core.security.exceptions import (
    AuthenticationError,
    IdentityProviderUnavailableError,
)
from agent_harness.domains.identity.identity_context import (
    IdentityContext,
    IdentityType,
)


class JWTValidator:
    def __init__(self) -> None:
        settings = get_settings()

        if not settings.oidc_issuer:
            raise ValueError("OIDC issuer is not configured")

        if not settings.oidc_audience:
            raise ValueError("OIDC audience is not configured")

        if not settings.oidc_jwks_url:
            raise ValueError("OIDC JWKS URL is not configured")

        self._issuer = settings.oidc_issuer
        self._audience = settings.oidc_audience
        self._algorithms = settings.oidc_allowed_algorithms

        self._jwks_client = PyJWKClient(
            settings.oidc_jwks_url,
            cache_jwk_set=True,
            lifespan=300,
            timeout=5,
        )

    async def validate(self, token: str) -> IdentityContext:
        try:
            signing_key = await asyncio.to_thread(
                self._jwks_client.get_signing_key_from_jwt,
                token,
            )

            claims: dict[str, Any] = jwt.decode(
                token,
                signing_key.key,
                algorithms=self._algorithms,
                issuer=self._issuer,
                audience=self._audience,
                options={
                    "require": ["exp", "iat", "iss", "aud", "sub"],
                },
                leeway=30,
            )

        except InvalidTokenError as exc:
            raise AuthenticationError("Invalid access token") from exc
        except (PyJWKClientError, OSError, TimeoutError) as exc:
            # JWKS retrieval runs in a worker thread; network/IdP failures can surface here.
            # Do not treat IdP outages as invalid user credentials.
            raise IdentityProviderUnavailableError("Identity provider is unavailable") from exc

        subject = claims.get("sub")

        if not isinstance(subject, str) or not subject:
            raise AuthenticationError("Token subject is missing")

        return IdentityContext(
            subject_id=subject,
            identity_type=IdentityType.HUMAN,
            email=claims.get("email"),
            display_name=claims.get("name"),
            issuer=claims.get("iss"),
            authentication_method="oidc",
        )
