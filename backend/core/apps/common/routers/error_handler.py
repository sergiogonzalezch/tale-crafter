from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

from apps.common.errors import (
    Conflict,
    DomainError,
    ExternalServiceError,
    NotFound,
    PermissionDenied,
    ValidationFailed,
)

STATUS_BY_ERROR = {
    NotFound: status.HTTP_404_NOT_FOUND,
    Conflict: status.HTTP_409_CONFLICT,
    ValidationFailed: status.HTTP_422_UNPROCESSABLE_ENTITY,
    PermissionDenied: status.HTTP_403_FORBIDDEN,
    ExternalServiceError: status.HTTP_502_BAD_GATEWAY,
}


def handle_exception(exc: Exception, context: dict) -> Response | None:
    """Give every API error the same shape: {"error": {code, message, details}}."""
    if isinstance(exc, DomainError):
        http_status = STATUS_BY_ERROR.get(type(exc), status.HTTP_400_BAD_REQUEST)
        return Response(_body(exc.code, str(exc), exc.context), status=http_status)
    response = exception_handler(exc, context)
    if response is None:
        return None  # unexpected error: Django answers 500 and logs it
    if isinstance(exc, ValidationError):
        response.data = _body("invalid", "Los datos enviados no son válidos", response.data)
    else:
        detail = response.data["detail"]
        response.data = _body(detail.code, str(detail), {})
    return response


def _body(code: str, message: str, details: object) -> dict:
    return {"error": {"code": code, "message": message, "details": details}}
