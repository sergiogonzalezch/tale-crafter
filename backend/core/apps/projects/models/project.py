from django.conf import settings
from django.db import models

from apps.common.models.mixins import TimestampedModel, UUIDModel


class Project(UUIDModel, TimestampedModel):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects"
    )
    name = models.CharField(max_length=200)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner", "name"], name="uq_project_owner_name")
        ]
