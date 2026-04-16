from pathlib import Path

content = """# couture/urls.py
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from back_couture.admin import admin_site
from back_couture.views import CustomLoginView

urlpatterns = [
    path('admin/login/', CustomLoginView.as_view(), name='admin_login'),
    path('admin/', admin_site.urls),
    path('api/confections/', include('apps.confections.urls')),
    path('api/ateliers/', include('apps.ateliers.urls')),
    path('api/paiements/', include('apps.paiements.urls')),
    path('api/users/', include('apps.users.urls')),
    path('api/sync/', include('apps.sync.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
"""

Path('back_couture/urls.py').write_text(content)
print("urls.py rewritten successfully")
