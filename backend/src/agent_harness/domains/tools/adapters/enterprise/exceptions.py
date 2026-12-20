
class EnterpriseAdapterError(Exception):
    """Base exception for enterprise adapter failures."""


class EnterpriseConnectionConfigurationError(EnterpriseAdapterError):
    """Connection configuration is invalid."""


class EnterpriseDestinationRejectedError(EnterpriseAdapterError):
    """Destination is outside the trusted destination policy."""


class EnterpriseCredentialResolutionError(EnterpriseAdapterError):
    """Credentials could not be resolved."""


class EnterpriseAuthenticationError(EnterpriseAdapterError):
    """The enterprise application rejected authentication."""


class EnterpriseRequestError(EnterpriseAdapterError):
    """The enterprise application rejected or failed a request."""


class EnterpriseResponseValidationError(EnterpriseAdapterError):
    """The response did not satisfy the registered output contract."""


class EnterpriseResponseTooLargeError(EnterpriseAdapterError):
    """The response exceeded the configured size limit."""

