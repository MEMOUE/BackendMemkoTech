from django.db import models
from django.core.validators import EmailValidator, MinLengthValidator


class ContactRequest(models.Model):
    """
    Modèle pour stocker les demandes de contact/devis
    """

    SERVICE_CHOICES = [
        ('web', 'Développement Web'),
        ('mobile', 'Application Mobile'),
        ('cloud', 'Infrastructure Cloud'),
        ('security', 'Cybersécurité'),
        ('ia', 'Intelligence Artificielle'),
        ('maintenance', 'Maintenance & Support'),
        ('consulting', 'Consulting IT'),
        ('other', 'Autre'),
    ]

    BUDGET_CHOICES = [
        ('<1M', 'Moins de 1M FCFA'),
        ('1M-5M', '1M - 5M FCFA'),
        ('5M-10M', '5M - 10M FCFA'),
        ('10M-25M', '10M - 25M FCFA'),
        ('>25M', 'Plus de 25M FCFA'),
        ('discuss', 'À discuter'),
    ]

    STATUS_CHOICES = [
        ('new', 'Nouvelle'),
        ('read', 'Lue'),
        ('in_progress', 'En cours'),
        ('quoted', 'Devis envoyé'),
        ('accepted', 'Acceptée'),
        ('rejected', 'Rejetée'),
    ]

    # Informations personnelles
    first_name = models.CharField(
        max_length=100,
        verbose_name="Prénom",
        validators=[MinLengthValidator(2)]
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name="Nom",
        validators=[MinLengthValidator(2)]
    )
    email = models.EmailField(
        verbose_name="Email",
        validators=[EmailValidator()]
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="Téléphone"
    )
    company = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="Entreprise"
    )

    # Détails du projet
    service = models.CharField(
        max_length=50,
        choices=SERVICE_CHOICES,
        verbose_name="Service"
    )
    project = models.TextField(
        verbose_name="Description du projet",
        validators=[MinLengthValidator(50)]
    )
    budget = models.CharField(
        max_length=20,
        choices=BUDGET_CHOICES,
        blank=True,
        null=True,
        verbose_name="Budget"
    )

    # Métadonnées
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name="Statut"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Date de modification"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Notes internes"
    )
    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True,
        verbose_name="Adresse IP"
    )
    user_agent = models.TextField(
        blank=True,
        null=True,
        verbose_name="User Agent"
    )

    class Meta:
        verbose_name = "Demande de contact"
        verbose_name_plural = "Demandes de contact"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['email']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.get_service_display()} ({self.created_at.strftime('%d/%m/%Y')})"

    def get_full_name(self):
        """Retourne le nom complet"""
        return f"{self.first_name} {self.last_name}"

    def mark_as_read(self):
        """Marque la demande comme lue"""
        if self.status == 'new':
            self.status = 'read'
            self.save(update_fields=['status', 'updated_at'])

    def mark_as_quoted(self):
        """Marque la demande comme ayant reçu un devis"""
        self.status = 'quoted'
        self.save(update_fields=['status', 'updated_at'])