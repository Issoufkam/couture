from django.urls import path
from .views import SyncView

urlpatterns = [
    path('watermelon/', SyncView.as_view(), name='watermelon_sync'),
]