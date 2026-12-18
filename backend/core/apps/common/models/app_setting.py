from django.db import models

from .mixins import UUIDModel


class AppSetting(UUIDModel):
    """A value the user chooses on the Settings screen."""

    key = models.CharField(max_length=100, unique=True)
    value = models.JSONField()
