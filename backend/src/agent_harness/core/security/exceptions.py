class AuthenticationError(Exception):
    """Raised when authentication cannot be established."""


class IdentityProviderUnavailableError(Exception):
    """Raised when the identity provider or JWKS endpoint cannot be reached."""


class AuthorizationError(Exception):
    """Raised when an identity is not permitted to perform an action."""
