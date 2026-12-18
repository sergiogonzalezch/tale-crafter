from django.contrib.auth.models import AbstractUser

from apps.common.models.mixins import UUIDModel


class User(UUIDModel, AbstractUser):
    """Minimal account with a UUID key; authentication arrives in phase 5."""
