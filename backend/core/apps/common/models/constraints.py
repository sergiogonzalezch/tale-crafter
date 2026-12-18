from django.db import models


def choices_check(field: str, choices: type[models.TextChoices], *, name: str):
    """CHECK constraint that keeps an enumerated column within its choices."""
    return models.CheckConstraint(condition=models.Q(**{f"{field}__in": choices.values}), name=name)
