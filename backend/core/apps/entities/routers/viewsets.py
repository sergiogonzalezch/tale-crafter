from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.permissions import OwnedQuerysetMixin
from apps.entities.filters.content_filter import ContentFilter
from apps.entities.filters.entity_filter import EntityFilter
from apps.entities.models import Entity, EntityContent
from config.container import content_service, entity_service

from .serializers import (
    ContentCreateSerializer,
    ContentSerializer,
    ContentUpdateSerializer,
    EntityCreateSerializer,
    EntitySerializer,
    EntityUpdateSerializer,
)


class EntityViewSet(OwnedQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = Entity.objects.order_by("-created_at", "id")
    serializer_class = EntitySerializer
    filterset_class = EntityFilter
    owner_lookup = "project__owner_id"

    @extend_schema(request=EntityCreateSerializer, responses={201: EntitySerializer})
    def create(self, request):
        data = EntityCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        entity = entity_service().create(owner_id=request.user.pk, **data.validated_data)
        return Response(EntitySerializer(entity).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=EntityUpdateSerializer, responses=EntitySerializer)
    def partial_update(self, request, pk):
        data = EntityUpdateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        entity = entity_service().update(
            owner_id=request.user.pk, entity_id=pk, **data.validated_data
        )
        return Response(EntitySerializer(entity).data)

    def destroy(self, request, pk):
        entity_service().delete(owner_id=request.user.pk, entity_id=pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ContentViewSet(OwnedQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = EntityContent.objects.order_by("-created_at", "id")
    serializer_class = ContentSerializer
    filterset_class = ContentFilter
    owner_lookup = "entity__project__owner_id"

    @extend_schema(request=ContentCreateSerializer, responses={201: ContentSerializer})
    def create(self, request):
        data = ContentCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        content = content_service().promote(owner_id=request.user.pk, **data.validated_data)
        return Response(ContentSerializer(content).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=ContentUpdateSerializer, responses=ContentSerializer)
    def partial_update(self, request, pk):
        data = ContentUpdateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        content = content_service().edit(
            owner_id=request.user.pk, content_id=pk, **data.validated_data
        )
        return Response(ContentSerializer(content).data)

    @extend_schema(request=None, responses=ContentSerializer)
    @action(detail=True, methods=["post"])
    def confirm(self, request, pk):
        content = content_service().confirm(owner_id=request.user.pk, content_id=pk)
        return Response(ContentSerializer(content).data)

    @extend_schema(request=None, responses=ContentSerializer)
    @action(detail=True, methods=["post"])
    def discard(self, request, pk):
        content = content_service().discard(owner_id=request.user.pk, content_id=pk)
        return Response(ContentSerializer(content).data)
