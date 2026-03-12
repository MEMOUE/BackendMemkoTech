from rest_framework import status
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from django.core.mail import send_mail, BadHeaderError
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
import logging

from .models import ContactRequest
from .serializers import ContactRequestSerializer

logger = logging.getLogger(__name__)


class ContactRateThrottle(AnonRateThrottle):
    """
    Rate limiting personnalisé pour les demandes de contact
    """
    rate = '10/hour'


@api_view(['POST'])
@throttle_classes([ContactRateThrottle])
def contact_request_view(request):
    """
    API endpoint pour recevoir les demandes de contact

    POST /api/contact/

    Body (JSON):
    {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "phone": "+221 78 123 45 67",
        "company": "Ma Société",
        "service": "web",
        "project": "Description détaillée du projet...",
        "budget": "1M-5M"
    }

    Returns:
        201: Demande créée et email envoyé avec succès
        400: Données invalides
        429: Trop de requêtes
        500: Erreur serveur
    """

    try:
        # Valider les données avec le serializer
        serializer = ContactRequestSerializer(data=request.data)

        if not serializer.is_valid():
            logger.warning(f"Validation échouée: {serializer.errors}")
            return Response(
                {
                    'success': False,
                    'message': 'Données invalides',
                    'errors': serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Récupérer les métadonnées de la requête
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')

        # Sauvegarder la demande en base de données
        contact_request = serializer.save(
            ip_address=ip_address,
            user_agent=user_agent
        )

        logger.info(f"Nouvelle demande de contact créée: ID={contact_request.id}, Email={contact_request.email}")

        # Envoyer l'email de notification
        email_sent = send_contact_notification_email(contact_request)

        if email_sent:
            logger.info(f"Email de notification envoyé pour la demande ID={contact_request.id}")
        else:
            logger.error(f"Échec de l'envoi de l'email pour la demande ID={contact_request.id}")

        # Envoyer l'email de confirmation au client
        confirmation_sent = send_client_confirmation_email(contact_request)

        return Response(
            {
                'success': True,
                'message': 'Votre demande a été envoyée avec succès ! Nous vous recontacterons dans les plus brefs délais.',
                'data': {
                    'id': contact_request.id,
                    'email_sent': email_sent,
                    'confirmation_sent': confirmation_sent
                }
            },
            status=status.HTTP_201_CREATED
        )

    except BadHeaderError:
        logger.error("BadHeaderError: Tentative d'injection dans les headers d'email")
        return Response(
            {
                'success': False,
                'message': 'Erreur de sécurité détectée'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    except Exception as e:
        logger.exception(f"Erreur inattendue lors du traitement de la demande: {str(e)}")
        return Response(
            {
                'success': False,
                'message': 'Une erreur est survenue. Veuillez réessayer ou nous contacter directement.'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def get_client_ip(request):
    """
    Récupère l'adresse IP du client
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def send_contact_notification_email(contact_request):
    """
    Envoie un email de notification à l'équipe MemkoTech

    Args:
        contact_request: Instance de ContactRequest

    Returns:
        bool: True si l'email a été envoyé, False sinon
    """
    try:
        # Préparer le contexte pour le template
        context = {
            'contact': contact_request,
            'service_display': contact_request.get_service_display(),
            'budget_display': contact_request.get_budget_display() if contact_request.budget else 'Non renseigné',
        }

        # Créer le corps de l'email en texte brut
        message = f"""
🎯 NOUVELLE DEMANDE DE DEVIS - MEMKOTECH

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 INFORMATIONS CLIENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Nom complet    : {contact_request.get_full_name()}
Email          : {contact_request.email}
Téléphone      : {contact_request.phone or 'Non renseigné'}
Entreprise     : {contact_request.company or 'Non renseigné'}

🛠️ DÉTAILS DU PROJET
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Service        : {contact_request.get_service_display()}
Budget estimé  : {contact_request.get_budget_display() if contact_request.budget else 'Non renseigné'}

📝 DESCRIPTION DU PROJET
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{contact_request.project}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📅 Date de soumission : {contact_request.created_at.strftime('%d/%m/%Y à %H:%M')}
🆔 ID de la demande   : {contact_request.id}
🌐 Adresse IP         : {contact_request.ip_address or 'Non disponible'}
⏰ Action requise     : Réponse sous 24h

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Cet email a été généré automatiquement par le système de contact MemkoTech.
        """

        # Sujet de l'email
        subject = f'🎯 Nouvelle demande de devis - {contact_request.get_service_display()} - {contact_request.get_full_name()}'

        # Envoyer l'email
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.DEFAULT_FROM_EMAIL],
            fail_silently=False,
        )

        return True

    except Exception as e:
        logger.exception(f"Erreur lors de l'envoi de l'email de notification: {str(e)}")
        return False


def send_client_confirmation_email(contact_request):
    """
    Envoie un email de confirmation au client

    Args:
        contact_request: Instance de ContactRequest

    Returns:
        bool: True si l'email a été envoyé, False sinon
    """
    try:
        # Message de confirmation pour le client
        message = f"""
Bonjour {contact_request.first_name},

Nous avons bien reçu votre demande de devis concernant : {contact_request.get_service_display()}.

Notre équipe va étudier votre projet et vous recontactera dans les plus brefs délais (généralement sous 24h).

Récapitulatif de votre demande :
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Service        : {contact_request.get_service_display()}
Budget estimé  : {contact_request.get_budget_display() if contact_request.budget else 'Non renseigné'}
Date           : {contact_request.created_at.strftime('%d/%m/%Y à %H:%M')}

En attendant notre retour, n'hésitez pas à nous contacter :
📞 +225 07 59 19 40 84 / +221 78 488 67 52
📧 contact@memkotech.com

Cordialement,
L'équipe MemkoTech

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MemkoTech - Excellence technologique et innovation
🌐 www.memkotech.com
📍 Abidjan, Côte d'Ivoire | Dakar, Sénégal
        """

        # Envoyer l'email
        send_mail(
            subject='✅ Confirmation de réception - MemkoTech',
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[contact_request.email],
            fail_silently=False,
        )

        return True

    except Exception as e:
        logger.exception(f"Erreur lors de l'envoi de l'email de confirmation: {str(e)}")
        return False


@api_view(['GET'])
def health_check(request):
    """
    Endpoint de santé pour vérifier que l'API fonctionne

    GET /api/health/
    """
    return Response({
        'status': 'ok',
        'message': 'API MemkoTech opérationnelle'
    })