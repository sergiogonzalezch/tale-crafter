from rest_framework import viewsets

from apps.common.permissions import OwnedQuerysetMixin
from apps.documents.filters.document_filter import DocumentFilter
from apps.documents.models import Document

from .serializers import DocumentSerializer


class DocumentViewSet(OwnedQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    """Metadata only: uploading files arrives in phase 9."""

    queryset = Document.objects.order_by("-created_at", "id")
    serializer_class = DocumentSerializer
    filterset_class = DocumentFilter
    owner_lookup = "project__owner_id"
