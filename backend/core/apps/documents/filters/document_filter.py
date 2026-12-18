import django_filters as df

from apps.documents.models import Document


class DocumentFilter(df.FilterSet):
    project_id = df.UUIDFilter()
    q = df.CharFilter(field_name="filename", lookup_expr="icontains")

    class Meta:
        model = Document
        fields = ["status"]
