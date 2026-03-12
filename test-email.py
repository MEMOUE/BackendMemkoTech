#!/usr/bin/env python
"""
Script de test pour vérifier la configuration SMTP de MemkoTech

Usage:
    python test_email.py
"""

import os
import sys
import django

# Configuration du projet Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'BackMemkoTech.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings


def test_smtp_connection():
    """
    Teste la connexion au serveur SMTP et l'envoi d'un email
    """
    print("=" * 60)
    print("🔍 TEST DE CONFIGURATION SMTP - MEMKOTECH")
    print("=" * 60)
    print()

    # Afficher la configuration
    print("📋 Configuration SMTP actuelle :")
    print(f"   - Serveur    : {settings.EMAIL_HOST}")
    print(f"   - Port       : {settings.EMAIL_PORT}")
    print(f"   - SSL        : {settings.EMAIL_USE_SSL}")
    print(f"   - Utilisateur: {settings.EMAIL_HOST_USER}")
    print(f"   - From       : {settings.DEFAULT_FROM_EMAIL}")
    print()

    # Demander l'email de destination
    to_email = input("📧 Entrez l'adresse email de destination (par défaut: contact@memkotech.com): ").strip()
    if not to_email:
        to_email = 'contact@memkotech.com'

    print()
    print("📤 Tentative d'envoi d'email de test...")
    print()

    try:
        # Envoyer l'email de test
        result = send_mail(
            subject='✅ Test SMTP - MemkoTech',
            message='''
Bonjour,

Ceci est un email de test pour vérifier la configuration SMTP de MemkoTech.

Si vous recevez cet email, cela signifie que :
✅ La configuration SMTP est correcte
✅ Les credentials sont valides
✅ Le serveur mail.memkotech.com est accessible
✅ L'envoi d'emails fonctionne parfaitement

Détails de l'envoi :
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Serveur SMTP : mail.memkotech.com
Port         : 465 (SSL)
From         : contact@memkotech.com

Système MemkoTech - Envoi automatique de test
            ''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
            fail_silently=False,
        )

        if result == 1:
            print("✅ Email de test envoyé avec succès !")
            print(f"📬 Vérifiez la boîte de réception de : {to_email}")
            print()
            print("=" * 60)
            print("✨ Configuration SMTP validée !")
            print("=" * 60)
            return True
        else:
            print("⚠️  L'email n'a pas été envoyé (résultat inattendu)")
            return False

    except Exception as e:
        print("❌ ERREUR lors de l'envoi de l'email :")
        print(f"   {type(e).__name__}: {str(e)}")
        print()
        print("🔧 Suggestions de dépannage :")
        print("   1. Vérifiez que le fichier .env contient les bonnes informations")
        print("   2. Vérifiez le mot de passe de contact@memkotech.com")
        print("   3. Vérifiez que le serveur mail.memkotech.com est accessible")
        print("   4. Vérifiez les logs Django pour plus de détails")
        print()
        print("=" * 60)
        return False


def test_import_contactrequest():
    """
    Teste l'import du modèle ContactRequest
    """
    print()
    print("🔍 Test d'import du modèle ContactRequest...")

    try:
        from ServiceMail.models import ContactRequest
        print("✅ Modèle ContactRequest importé avec succès")

        # Compter les demandes
        count = ContactRequest.objects.count()
        print(f"📊 Nombre de demandes de contact en base : {count}")

        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'import : {e}")
        return False


if __name__ == '__main__':
    print()

    # Test 1 : Import du modèle
    test1 = test_import_contactrequest()

    # Test 2 : SMTP
    test2 = test_smtp_connection()

    print()

    if test1 and test2:
        print("🎉 Tous les tests sont passés avec succès !")
        sys.exit(0)
    else:
        print("⚠️  Certains tests ont échoué. Consultez les messages ci-dessus.")
        sys.exit(1)