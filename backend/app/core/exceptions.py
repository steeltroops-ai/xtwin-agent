"""Custom exception classes."""

from typing import Any


class XTwinException(Exception):
    """Base exception for XTwin Agent."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ConfigurationError(XTwinException):
    """Raised when configuration is invalid."""

    pass


class DatabaseError(XTwinException):
    """Raised when database operation fails."""

    pass


class AuthenticationError(XTwinException):
    """Raised when authentication fails."""

    pass


class AuthorizationError(XTwinException):
    """Raised when user lacks required permissions."""

    pass


class ValidationError(XTwinException):
    """Raised when data validation fails."""

    pass


class NotFoundError(XTwinException):
    """Raised when requested resource is not found."""

    pass


class ConflictError(XTwinException):
    """Raised when operation conflicts with existing state."""

    pass


class RateLimitError(XTwinException):
    """Raised when rate limit is exceeded."""

    pass


class ExternalServiceError(XTwinException):
    """Raised when external service (OpenAI, Twitter, etc.) fails."""

    pass


class TwitterAPIError(ExternalServiceError):
    """Raised when Twitter API operation fails."""

    pass


class OpenAIAPIError(ExternalServiceError):
    """Raised when OpenAI API operation fails."""

    pass


class StyleProfileError(XTwinException):
    """Raised when style profile operation fails."""

    pass


class ContentGenerationError(XTwinException):
    """Raised when content generation fails."""

    pass
