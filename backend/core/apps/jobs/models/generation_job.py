from django.db import models

from apps.common.models.mixins import TimestampedModel, UUIDModel


class GenerationJob(UUIDModel, TimestampedModel):
    class Modality(models.TextChoices):
        TEXT_RAG = "text_rag"

    class Status(models.TextChoices):
        QUEUED = "queued"
        PROCESSING = "processing"
        COMPLETED = "completed"
        FAILED = "failed"

    entity = models.ForeignKey("entities.Entity", on_delete=models.CASCADE, related_name="jobs")
    modality = models.CharField(max_length=30, choices=Modality.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    parameters = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default="")
