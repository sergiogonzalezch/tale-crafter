class OwnedQuerysetMixin:
    """Single point that restricts every query to the authenticated owner (SEC-003)."""

    owner_lookup: str  # path from the model to the owner, e.g. "project__owner_id"
    lookup_value_converter = "uuid"

    def get_queryset(self):
        return super().get_queryset().filter(**{self.owner_lookup: self.request.user.pk})
