"""
URL configuration for IRMS project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),

    # App URLs
    path('incidents/', include('incidents.urls')),
    path('playbooks/', include('playbooks.urls')),
    path('evidence/', include('evidence.urls')),
    path('notifications/', include('notifications.urls')),
    path('compliance/', include('compliance.urls')),
    path('siem/', include('siem.urls')),
    path('reports/', include('reports.urls')),

    # API URLs
    path('api/', include('irms.api_urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customize admin site
admin.site.site_header = "IRMS Administration"
admin.site.site_title = "IRMS Admin Portal"
admin.site.index_title = "Incident Response Management System"
