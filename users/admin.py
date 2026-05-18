"""
Configuration de l'interface admin Django pour les utilisateurs.
Permet de gérer les comptes depuis /admin/
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Etudiant, Professeur


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin pour les utilisateurs avec le champ rôle."""
    list_display = ('username', 'first_name', 'last_name', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('last_name',)

    # Ajouter le champ 'role' dans les formulaires
    fieldsets = UserAdmin.fieldsets + (
        ('Rôle GesNotes', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Rôle GesNotes', {'fields': ('role',)}),
    )


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    """Admin pour les étudiants."""
    list_display = ('matricule', 'get_nom_complet', 'filiere', 'get_email')
    list_filter = ('filiere',)
    search_fields = ('matricule', 'user__first_name', 'user__last_name', 'user__username')
    ordering = ('matricule',)

    def get_nom_complet(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_nom_complet.short_description = 'Nom complet'

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'


@admin.register(Professeur)
class ProfesseurAdmin(admin.ModelAdmin):
    """Admin pour les professeurs."""
    list_display = ('get_nom_complet', 'specialite', 'get_email')
    search_fields = ('user__first_name', 'user__last_name', 'specialite')

    def get_nom_complet(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_nom_complet.short_description = 'Nom complet'

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'
