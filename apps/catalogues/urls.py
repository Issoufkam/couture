from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategorieViewSet, ModeleCoutureViewSet

router = DefaultRouter()
router.register('categories', CategorieViewSet, basename='categorie')
router.register('modeles', ModeleCoutureViewSet, basename='modele-couture')

urlpatterns = [
    path('', include(router.urls)),
]
