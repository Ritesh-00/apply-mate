class ApplyMateError(Exception):
    """Base exception for all ApplyMate domain errors."""

    def __init__(self, message: str, detail: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail


class ConfigurationError(ApplyMateError):
    """Raised when required application configuration is missing or invalid."""


class DocumentParseError(ApplyMateError):
    """Raised when a resume or uploaded document cannot be parsed."""


class ExternalServiceError(ApplyMateError):
    """Raised when an upstream API (LLM, Tavily, Job Board, Email) fails."""


class NotFoundError(ApplyMateError):
    """Raised when a requested resource does not exist."""


class AuthenticationError(ApplyMateError):
    """Raised when authentication or token verification fails."""
