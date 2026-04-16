from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views_serializers import NoteAtelierViewSet

router = DefaultRouter()
router.register('ateliers', NoteAtelierViewSet, basename='note-atelier')

urlpatterns = [
    path('', include(router.urls)),
]
