from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MessageChatViewSet

router = DefaultRouter()
router.register('messages', MessageChatViewSet, basename='message-chat')

urlpatterns = [
    path('', include(router.urls)),
]
