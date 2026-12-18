from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel


class MediaType(models.TextChoices):
    IMAGE = "image"


class MediaAsset(UUIDModel, TimestampedModel):
    job = models.ForeignKey(
        "jobs.GenerationJob", on_delete=models.CASCADE, related_name="media_assets"
    )
    media_type = models.CharField(max_length=20, choices=MediaType.choices)
    storage_path = models.CharField(max_length=500)
    mime_type = models.CharField(max_length=100)
    file_size_bytes = models.PositiveBigIntegerField()
    technical_metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [choices_check("media_type", MediaType, name="ck_media_type")]
