import django_filters as df

from apps.entities.models import EntityContent


class ContentFilter(df.FilterSet):
    entity_id = df.UUIDFilter()
    q = df.CharFilter(field_name="body", lookup_expr="icontains")

    class Meta:
        model = EntityContent
        fields = ["category", "state"]
