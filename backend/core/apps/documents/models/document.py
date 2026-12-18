from django.db import models

from apps.common.models.mixins import TimestampedModel, UUIDModel


class Document(UUIDModel, TimestampedModel):
    class Status(models.TextChoices):
        QUEUED = "queued"
        INDEXED = "indexed"
        FAILED = "failed"

    project = models.ForeignKey(
        "projects.Project", on_delete=models.CASCADE, related_name="documents"
    )
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10)
    storage_path = models.CharField(max_length=500)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
