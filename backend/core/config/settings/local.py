from .base import *  # noqa
from .base import REST_FRAMEWORK

DEBUG = True
# Only to try the API by hand before the real login of phase 5.
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.BasicAuthentication"],
}
