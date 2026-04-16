# couture/urls.py
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from back_couture.views import CustomLoginView

urlpatterns = [
    path('admin/login/', CustomLoginView.as_view(), name='admin_login'),
    path('admin/', admin.site.urls),
    path('api/confections/', include('apps.confections.urls')),
    path('api/ateliers/', include('apps.ateliers.urls')),
    path('api/paiements/', include('apps.paiements.urls')),
    path('api/users/', include('apps.users.urls')),
    path('api/sync/', include('apps.sync.urls')),
    path('api/catalogues/', include('apps.catalogues.urls')),
    path('api/logistique/', include('apps.logistique.urls')),
    path('api/feedbacks/', include('apps.feedbacks.urls')),
    path('api/chat/', include('apps.chat.urls')),
    # Documentation API (Spectacular)
    path('api/schema/', include([
        path('', (__import__('drf_spectacular.views', fromlist=['SpectacularAPIView']).SpectacularAPIView).as_view(), name='schema'),
        path('swagger-ui/', (__import__('drf_spectacular.views', fromlist=['SpectacularSwaggerView']).SpectacularSwaggerView).as_view(url_name='schema'), name='swagger-ui'),
        path('redoc/', (__import__('drf_spectacular.views', fromlist=['SpectacularRedocView']).SpectacularRedocView).as_view(url_name='schema'), name='redoc'),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
