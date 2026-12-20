from collections.abc import Callable
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from agent_harness.core.security.authorization import AuthorizationService
from agent_harness.core.security.exceptions import (
    AuthenticationError,
    IdentityProviderUnavailableError,
)
from agent_harness.core.security.jwt_validator import JWTValidator
from agent_harness.domains.identity.identity_context import IdentityContext
from agent_harness.domains.identity.permissions import Permission

bearer_scheme = HTTPBearer(auto_error=False)
authorization_service = AuthorizationService()


@lru_cache(maxsize=1)
def get_jwt_validator() -> JWTValidator:
    return JWTValidator()


async def get_current_identity(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    validator: Annotated[
        JWTValidator,
        Depends(get_jwt_validator),
    ],
) -> IdentityContext:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        return await validator.validate(credentials.credentials)

    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except IdentityProviderUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity provider is unavailable",
        ) from exc


def require_permission(
    permission: Permission,
) -> Callable:
    async def dependency(
        identity: Annotated[IdentityContext, Depends(get_current_identity)],
    ) -> IdentityContext:
        if not authorization_service.has_permission(identity, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return identity

    return dependency
