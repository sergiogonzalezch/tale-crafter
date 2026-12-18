from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView
from rest_framework.routers import DefaultRouter

from apps.documents.routers.viewsets import DocumentViewSet
from apps.entities.routers.viewsets import ContentViewSet, EntityViewSet
from apps.projects.routers.viewsets import ProjectViewSet

router = DefaultRouter(use_regex_path=False)
router.include_format_suffixes = False  # JSON only
router.register("projects", ProjectViewSet)
router.register("documents", DocumentViewSet)
router.register("entities", EntityViewSet)
router.register("contents", ContentViewSet)

urlpatterns = [
    path("api/v1/", include(router.urls)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
]
