from django.db import models

from apps.common.models.mixins import TimestampedModel, UUIDModel


class Dossier(UUIDModel, TimestampedModel):
    entity = models.OneToOneField(
        "entities.Entity", on_delete=models.CASCADE, related_name="dossier"
    )
    # NULL until a link exists: several private dossiers must not collide.
    share_token = models.CharField(max_length=64, unique=True, null=True, blank=True)
    is_share_enabled = models.BooleanField(default=False)
