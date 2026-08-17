class DatabaseUnavailableError(RuntimeError):
    """Raised when the graph database cannot serve a request."""


class ResourceNotFoundError(RuntimeError):
    """Raised when a requested graph entity does not exist."""

