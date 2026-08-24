"""
URL configuration for storepos project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('django-admin/', admin.site.urls),
    # '/' is the open selling front end — no login wall. The back office
    # (products, profit, reports, settings) lives under /office/ instead.
    path('', RedirectView.as_view(pattern_name='sales:till', permanent=False)),
    path('office/', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('inventory/', include('inventory.urls')),
    path('sales/', include('sales.urls')),
]

# This app is only ever reached at 127.0.0.1 inside its own desktop window —
# there's no separate nginx/Apache in front of it — so it serves its own
# static assets and uploaded product photos directly, always (not just in
# DEBUG mode). That's exactly why this is safe here when it normally wouldn't be.
urlpatterns += staticfiles_urlpatterns()
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
