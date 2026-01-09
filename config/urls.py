"""
MYLMS URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Core
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    
    # Apps
    path('users/', include('apps.users.urls')),
    path('courses/', include('apps.Courses.urls')),
    path('streaks/', include('apps.Streaks.urls')),
    
    # API (future)
    path('api-auth/', include('rest_framework.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Debug toolbar
    try:
        import debug_toolbar
        urlpatterns = [path('__debug__/', include(debug_toolbar.urls))] + urlpatterns
    except ImportError:
        pass

# Error handlers
handler404 = 'apps.core.views.custom_404'
handler500 = 'apps.core.views.custom_500'