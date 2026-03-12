from django.urls import path
from . import views

app_name = 'ServiceMail'

urlpatterns = [
    # Endpoint principal pour les demandes de contact
    path('contact/', views.contact_request_view, name='contact_request'),

    # Health check
    path('health/', views.health_check, name='health_check'),
]