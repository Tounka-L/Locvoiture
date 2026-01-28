"""
URL configuration for locvoiture_core project.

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
from django.urls import path, include

from car_rental import views

urlpatterns = [
    path('admin/statistiques/', views.admin_stats_view, name='admin_stats'),
    path('admin/', admin.site.urls),
    path('', include('car_rental.urls')), # Vos vues créées précédemment
]

# Indispensable pour afficher les images des véhicules [cite: 76, 101]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
admin.site.site_header = "LocVoiture Administration"
admin.site.site_title = "LocVoiture Admin Portal"
admin.site.index_title = "Bienvenue sur le gestionnaire de flotte"
