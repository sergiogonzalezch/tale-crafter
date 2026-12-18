from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.common.permissions import OwnedQuerysetMixin
from apps.projects.filters.project_filter import ProjectFilter
from apps.projects.models import Project
from config.container import project_service

from .serializers import ProjectSerializer, ProjectWriteSerializer


class ProjectViewSet(OwnedQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = Project.objects.order_by("-created_at", "id")
    serializer_class = ProjectSerializer
    filterset_class = ProjectFilter
    owner_lookup = "owner_id"

    @extend_schema(request=ProjectWriteSerializer, responses={201: ProjectSerializer})
    def create(self, request):
        data = ProjectWriteSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        project = project_service().create(owner_id=request.user.pk, **data.validated_data)
        return Response(ProjectSerializer(project).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=ProjectWriteSerializer, responses=ProjectSerializer)
    def partial_update(self, request, pk):
        data = ProjectWriteSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        project = project_service().rename(
            owner_id=request.user.pk, project_id=pk, **data.validated_data
        )
        return Response(ProjectSerializer(project).data)

    def destroy(self, request, pk):
        project_service().delete(owner_id=request.user.pk, project_id=pk)
        return Response(status=status.HTTP_204_NO_CONTENT)
