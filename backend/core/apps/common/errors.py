class DomainError(Exception):
    """Business error. Routers translate it to HTTP in one place."""

    code = "domain_error"

    def __init__(self, message: str = "", **context):
        super().__init__(message or self.code)
        self.context = context


class NotFound(DomainError):
    code = "not_found"


class Conflict(DomainError):
    code = "conflict"


class ValidationFailed(DomainError):
    code = "validation_failed"


class PermissionDenied(DomainError):
    code = "permission_denied"


class ExternalServiceError(DomainError):
    code = "external_service_error"
