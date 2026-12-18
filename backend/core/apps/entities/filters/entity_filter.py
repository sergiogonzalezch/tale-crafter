import django_filters as df
from django.db import connection
from django.db.models.expressions import RawSQL

from apps.entities.models import Entity

# SQLite has no JSON "contains" operator.
SQLITE_IDS_WITH_TAG = """
SELECT entity.id FROM entities_entity AS entity, json_each(entity.tags) AS tag
WHERE tag.value = %s
"""


class EntityFilter(df.FilterSet):
    project_id = df.UUIDFilter()
    q = df.CharFilter(field_name="name", lookup_expr="icontains")
    tag = df.CharFilter(method="filter_tag")

    class Meta:
        model = Entity
        fields = ["entity_type"]

    def filter_tag(self, queryset, name, value):
        if connection.features.supports_json_field_contains:
            return queryset.filter(tags__contains=[value])
        return queryset.filter(id__in=RawSQL(SQLITE_IDS_WITH_TAG, [value]))
