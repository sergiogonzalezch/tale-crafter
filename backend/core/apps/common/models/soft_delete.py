from datetime import datetime

from django.db import models, transaction
from django.utils import timezone


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class SoftDeleteModel(models.Model):
    # Related names of the soft-deletable children that are deleted with this record.
    soft_delete_children: tuple[str, ...] = ()

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    @transaction.atomic
    def soft_delete(self, *, at: datetime | None = None) -> None:
        self.is_deleted = True
        self.deleted_at = at or timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])
        for related_name in self.soft_delete_children:
            for child in getattr(self, related_name).all():
                child.soft_delete(at=self.deleted_at)
