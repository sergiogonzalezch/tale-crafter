import pytest

from apps.common.errors import (
    Conflict,
    ExternalServiceError,
    NotFound,
    PermissionDenied,
    ValidationFailed,
)
from apps.common.routers.error_handler import handle_exception


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (NotFound, 404),
        (Conflict, 409),
        (ValidationFailed, 422),
        (PermissionDenied, 403),
        (ExternalServiceError, 502),
    ],
)
def test_domain_error_becomes_http_response(error, status):
    response = handle_exception(error("mensaje", field="x"), {})
    assert response.status_code == status
    assert response.data == {
        "error": {"code": error.code, "message": "mensaje", "details": {"field": "x"}}
    }


def test_unexpected_error_is_not_hidden():
    assert handle_exception(RuntimeError("bug"), {}) is None
