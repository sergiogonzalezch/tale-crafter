from django.db import models


class TextCategory(models.TextChoices):
    BACKSTORY = "backstory"
    APPEARANCE = "appearance"
    SCENE = "scene"
    LORE = "lore"
