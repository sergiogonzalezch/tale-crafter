from django.db import models

from apps.common.models.mixins import UUIDModel


class DossierSection(UUIDModel):
    dossier = models.ForeignKey(
        "dossiers.Dossier", on_delete=models.CASCADE, related_name="sections"
    )
    section_title = models.CharField(max_length=200)
    body_markdown = models.TextField(blank=True, default="")
    featured_asset = models.ForeignKey(
        "media.MediaAsset", on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]
