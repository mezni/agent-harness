class DatabaseAdapterError(Exception):
    """Base exception for database adapter failures."""


class DatabaseConfigurationError(DatabaseAdapterError):
    pass


class DatabaseQueryNotFoundError(DatabaseAdapterError):
    pass


class DatabaseAuthorizationError(DatabaseAdapterError):
    pass


class DatabaseQueryTimeoutError(DatabaseAdapterError):
    pass


class DatabaseResultLimitError(DatabaseAdapterError):
    pass


class DatabaseExecutionError(DatabaseAdapterError):
    pass
