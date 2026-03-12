from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API endpoints
    path('api/', include('ServiceMail.urls')),
]

# Configuration pour le développement
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Personnalisation de l'admin
admin.site.site_header = "MemkoTech Administration"
admin.site.site_title = "MemkoTech Admin"
admin.site.index_title = "Bienvenue sur le panneau d'administration MemkoTech"