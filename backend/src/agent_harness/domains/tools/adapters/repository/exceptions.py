class RepositoryAdapterError(Exception):
    """Base exception for repository adapter failures."""


class RepositoryNotFoundError(RepositoryAdapterError):
    pass


class RepositoryAuthenticationError(RepositoryAdapterError):
    pass


class RepositoryPermissionError(RepositoryAdapterError):
    pass


class RepositoryRateLimitError(RepositoryAdapterError):
    pass


class RepositoryProviderUnavailableError(RepositoryAdapterError):
    pass


class RepositoryResponseError(RepositoryAdapterError):
    pass
