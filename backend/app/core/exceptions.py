"""Custom exceptions."""


class RailGuardQLException(Exception):
    """Base exception for RailGuardQL."""

    def __init__(self, message: str, code: str = "INTERNAL_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AuthenticationError(RailGuardQLException):
    """Authentication failed."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTHENTICATION_FAILED")


class AuthorizationError(RailGuardQLException):
    """Authorization failed."""

    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, "AUTHORIZATION_FAILED")


class ResourceNotFoundError(RailGuardQLException):
    """Resource not found."""

    def __init__(self, resource: str, resource_id: str):
        message = f"{resource} with id '{resource_id}' not found"
        super().__init__(message, "RESOURCE_NOT_FOUND")


class ValidationError(RailGuardQLException):
    """Validation error."""

    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class ConflictError(RailGuardQLException):
    """Resource conflict."""

    def __init__(self, message: str):
        super().__init__(message, "CONFLICT")


class ExternalAPIError(RailGuardQLException):
    """External API error."""

    def __init__(self, service: str, message: str):
        full_message = f"{service} API error: {message}"
        super().__init__(full_message, "EXTERNAL_API_ERROR")
