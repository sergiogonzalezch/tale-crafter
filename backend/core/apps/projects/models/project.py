from django.conf import settings
from django.db import models

from apps.common.models.mixins import TimestampedModel, UUIDModel
from apps.common.models.soft_delete import SoftDeleteModel


class Project(UUIDModel, TimestampedModel, SoftDeleteModel):
    soft_delete_children = ("documents", "entities")

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects"
    )
    name = models.CharField(max_length=200)
    embedding_model = models.CharField(max_length=200, blank=True, default="")
    embedding_dims = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                condition=models.Q(is_deleted=False),
                name="uq_project_owner_name",
            )
        ]
