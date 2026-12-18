from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import UUIDModel


class AssetRole(models.TextChoices):
    AVATAR = "avatar"
    BANNER = "banner"
    GALLERY = "gallery"


class EntityAsset(UUIDModel):
    entity = models.ForeignKey("entities.Entity", on_delete=models.CASCADE, related_name="assets")
    media_asset = models.ForeignKey(
        "media.MediaAsset", on_delete=models.CASCADE, related_name="entity_assets"
    )
    role = models.CharField(max_length=20, choices=AssetRole.choices)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]
        constraints = [
            models.UniqueConstraint(
                fields=["entity", "media_asset", "role"], name="uq_entity_asset_role"
            ),
            choices_check("role", AssetRole, name="ck_entity_asset_role"),
        ]
