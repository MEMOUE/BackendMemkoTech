from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import ContactRequest


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    """
    Administration des demandes de contact
    """

    list_display = [
        'id',
        'colored_status',
        'full_name_display',
        'email',
        'phone',
        'service_display',
        'budget_display',
        'created_at_display',
        'action_buttons',
    ]

    list_filter = [
        'status',
        'service',
        'budget',
        'created_at',
    ]

    search_fields = [
        'first_name',
        'last_name',
        'email',
        'phone',
        'company',
        'project',
    ]

    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'ip_address',
        'user_agent',
        'full_name_display',
    ]

    fieldsets = (
        ('📋 Informations de la demande', {
            'fields': (
                'id',
                'status',
                'created_at',
                'updated_at',
            )
        }),
        ('👤 Informations client', {
            'fields': (
                'first_name',
                'last_name',
                'email',
                'phone',
                'company',
            )
        }),
        ('🛠️ Détails du projet', {
            'fields': (
                'service',
                'project',
                'budget',
            )
        }),
        ('📝 Notes et suivi', {
            'fields': (
                'notes',
            ),
            'classes': ('collapse',)
        }),
        ('🔍 Métadonnées techniques', {
            'fields': (
                'ip_address',
                'user_agent',
            ),
            'classes': ('collapse',)
        }),
    )

    list_per_page = 20
    date_hierarchy = 'created_at'
    ordering = ['-created_at']

    actions = [
        'mark_as_read',
        'mark_as_quoted',
        'mark_as_accepted',
        'mark_as_rejected',
    ]

    def colored_status(self, obj):
        """Affiche le statut avec une couleur"""
        colors = {
            'new': '#ef4444',  # Rouge
            'read': '#f59e0b',  # Orange
            'in_progress': '#3b82f6',  # Bleu
            'quoted': '#8b5cf6',  # Violet
            'accepted': '#10b981',  # Vert
            'rejected': '#6b7280',  # Gris
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-weight: 600; font-size: 0.75rem;">{}</span>',
            color,
            obj.get_status_display()
        )

    colored_status.short_description = 'Statut'
    colored_status.admin_order_field = 'status'

    def full_name_display(self, obj):
        """Affiche le nom complet avec icône"""
        return format_html(
            '<strong>👤 {} {}</strong>',
            obj.first_name,
            obj.last_name
        )

    full_name_display.short_description = 'Nom complet'
    full_name_display.admin_order_field = 'last_name'

    def service_display(self, obj):
        """Affiche le service avec icône"""
        icons = {
            'web': '🌐',
            'mobile': '📱',
            'cloud': '☁️',
            'security': '🔒',
            'ia': '🤖',
            'maintenance': '🔧',
            'consulting': '💼',
            'other': '➕',
        }
        icon = icons.get(obj.service, '📋')
        return f"{icon} {obj.get_service_display()}"

    service_display.short_description = 'Service'
    service_display.admin_order_field = 'service'

    def budget_display(self, obj):
        """Affiche le budget avec icône"""
        if obj.budget:
            return f"💰 {obj.get_budget_display()}"
        return "❓ Non renseigné"

    budget_display.short_description = 'Budget'
    budget_display.admin_order_field = 'budget'

    def created_at_display(self, obj):
        """Affiche la date de création formatée"""
        return format_html(
            '<span title="{}">📅 {}</span>',
            obj.created_at.strftime('%d/%m/%Y %H:%M:%S'),
            obj.created_at.strftime('%d/%m/%Y à %H:%M')
        )

    created_at_display.short_description = 'Date de soumission'
    created_at_display.admin_order_field = 'created_at'

    def action_buttons(self, obj):
        """Boutons d'action rapides"""
        if obj.status == 'new':
            return format_html(
                '<a class="button" href="mailto:{}" target="_blank" '
                'style="background-color: #2563eb; color: white; padding: 5px 10px; '
                'text-decoration: none; border-radius: 4px; font-size: 12px;">✉️ Répondre</a>',
                obj.email
            )
        return '-'

    action_buttons.short_description = 'Actions'

    def mark_as_read(self, request, queryset):
        """Action: Marquer comme lue"""
        updated = queryset.filter(status='new').update(status='read')
        self.message_user(
            request,
            f"{updated} demande(s) marquée(s) comme lue(s)."
        )

    mark_as_read.short_description = "✅ Marquer comme lue(s)"

    def mark_as_quoted(self, request, queryset):
        """Action: Marquer comme devis envoyé"""
        updated = queryset.exclude(status__in=['accepted', 'rejected']).update(status='quoted')
        self.message_user(
            request,
            f"{updated} demande(s) marquée(s) comme devis envoyé."
        )

    mark_as_quoted.short_description = "📄 Marquer comme devis envoyé"

    def mark_as_accepted(self, request, queryset):
        """Action: Marquer comme acceptée"""
        updated = queryset.update(status='accepted')
        self.message_user(
            request,
            f"{updated} demande(s) marquée(s) comme acceptée(s)."
        )

    mark_as_accepted.short_description = "✅ Marquer comme acceptée(s)"

    def mark_as_rejected(self, request, queryset):
        """Action: Marquer comme rejetée"""
        updated = queryset.update(status='rejected')
        self.message_user(
            request,
            f"{updated} demande(s) marquée(s) comme rejetée(s)."
        )

    mark_as_rejected.short_description = "❌ Marquer comme rejetée(s)"

    def has_delete_permission(self, request, obj=None):
        """Empêcher la suppression des demandes (sauf superuser)"""
        return request.user.is_superuser

    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }