from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('about/', TemplateView.as_view(template_name='about.html'), name='about'),
    path('contact/', TemplateView.as_view(template_name='contact.html'), name='contact'),
    
    # App URLs
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('reports/', include('apps.reports.urls', namespace='reports')),
    path('law-enforcement/', include('apps.law_enforcement.urls', namespace='law_enforcement')),
    path('analytics/', include('apps.analytics.urls', namespace='analytics')),
    path('notifications/', include('apps.notifications.urls', namespace='notifications')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customize admin site
admin.site.site_header = "Kidnapping Crime Reporting System"
admin.site.site_title = "KCRS Admin"
admin.site.index_title = "Administration Dashboard"