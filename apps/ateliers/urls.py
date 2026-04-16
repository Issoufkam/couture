from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AtelierViewSet, AffectationViewSet

router = DefaultRouter()
router.register(r'ateliers', AtelierViewSet)
router.register(r'affectations', AffectationViewSet)

urlpatterns = [
    path('', include(router.urls)),
]