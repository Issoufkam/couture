from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    CustomTokenObtainPairView, RegisterView, ProfileView,
    ArtisanListView, MonProfilArtisanView, CheckTelephoneView,
    RequestOTPView, VerifyOTPView, DeviceTokenViewSet
)

router = DefaultRouter()
router.register('devices', DeviceTokenViewSet, basename='device')

urlpatterns = [
    # Auth JWT
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/', ProfileView.as_view(), name='profile'),
    # A — Artisans
    path('artisans/', ArtisanListView.as_view(), name='artisan_list'),
    path('artisans/mon-profil/', MonProfilArtisanView.as_view(), name='mon_profil_artisan'),
    path('artisans/check/', CheckTelephoneView.as_view(), name='check_telephone'),
    # C — OTP
    path('otp/request/', RequestOTPView.as_view(), name='otp_request'),
    path('otp/verify/', VerifyOTPView.as_view(), name='otp_verify'),
    # Dispositifs (Push)
    path('', include(router.urls)),
]