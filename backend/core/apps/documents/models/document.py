from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel
from apps.common.models.soft_delete import SoftDeleteModel


class DocumentStatus(models.TextChoices):
    QUEUED = "queued"
    INDEXED = "indexed"
    FAILED = "failed"


class Document(UUIDModel, TimestampedModel, SoftDeleteModel):
    Status = DocumentStatus

    project = models.ForeignKey(
        "projects.Project", on_delete=models.CASCADE, related_name="documents"
    )
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10)
    storage_path = models.CharField(max_length=500)
    content_hash = models.CharField(max_length=64, blank=True, default="")
    status = models.CharField(
        max_length=20, choices=DocumentStatus.choices, default=DocumentStatus.QUEUED
    )

    class Meta:
        constraints = [choices_check("status", DocumentStatus, name="ck_document_status")]
