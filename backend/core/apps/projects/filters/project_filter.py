import django_filters as df

from apps.projects.models import Project


class ProjectFilter(df.FilterSet):
    q = df.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Project
        fields = []
