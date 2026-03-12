from rest_framework import serializers
from .models import ContactRequest


class ContactRequestSerializer(serializers.ModelSerializer):
    """
    Serializer pour les demandes de contact
    """

    class Meta:
        model = ContactRequest
        fields = [
            'id',
            'first_name',
            'last_name',
            'email',
            'phone',
            'company',
            'service',
            'project',
            'budget',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate_first_name(self, value):
        """Valide le prénom"""
        if len(value) < 2:
            raise serializers.ValidationError(
                "Le prénom doit contenir au moins 2 caractères."
            )
        return value.strip()

    def validate_last_name(self, value):
        """Valide le nom"""
        if len(value) < 2:
            raise serializers.ValidationError(
                "Le nom doit contenir au moins 2 caractères."
            )
        return value.strip()

    def validate_email(self, value):
        """Valide l'email"""
        return value.lower().strip()

    def validate_project(self, value):
        """Valide la description du projet"""
        if len(value) < 50:
            raise serializers.ValidationError(
                "La description du projet doit contenir au moins 50 caractères."
            )
        return value.strip()

    def validate_phone(self, value):
        """Valide le numéro de téléphone (si fourni)"""
        if value:
            # Nettoie les espaces
            value = value.strip()
            # Vérifie que ce n'est pas vide après nettoyage
            if not value:
                return None
        return value

    def validate(self, data):
        """
        Validation globale
        """
        # Vérifier que le service est valide
        valid_services = [choice[0] for choice in ContactRequest.SERVICE_CHOICES]
        if data.get('service') not in valid_services:
            raise serializers.ValidationError({
                'service': 'Service invalide.'
            })

        # Vérifier que le budget est valide (si fourni)
        if data.get('budget'):
            valid_budgets = [choice[0] for choice in ContactRequest.BUDGET_CHOICES]
            if data['budget'] not in valid_budgets:
                raise serializers.ValidationError({
                    'budget': 'Budget invalide.'
                })

        return data


class ContactRequestListSerializer(serializers.ModelSerializer):
    """
    Serializer simplifié pour la liste des demandes (admin)
    """

    full_name = serializers.CharField(source='get_full_name', read_only=True)
    service_display = serializers.CharField(source='get_service_display', read_only=True)
    budget_display = serializers.CharField(source='get_budget_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = ContactRequest
        fields = [
            'id',
            'full_name',
            'email',
            'phone',
            'company',
            'service',
            'service_display',
            'budget',
            'budget_display',
            'status',
            'status_display',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields