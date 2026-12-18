from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel


class JobModality(models.TextChoices):
    TEXT_RAG = "text_rag"
    IMAGE_DIFFUSION = "image_diffusion"


class JobStatus(models.TextChoices):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class GenerationJob(UUIDModel, TimestampedModel):
    Modality = JobModality
    Status = JobStatus

    entity = models.ForeignKey("entities.Entity", on_delete=models.CASCADE, related_name="jobs")
    modality = models.CharField(max_length=30, choices=JobModality.choices)
    status = models.CharField(max_length=20, choices=JobStatus.choices, default=JobStatus.QUEUED)
    prompt = models.TextField(blank=True, default="")
    parameters = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default="")

    class Meta:
        constraints = [
            choices_check("modality", JobModality, name="ck_job_modality"),
            choices_check("status", JobStatus, name="ck_job_status"),
        ]
