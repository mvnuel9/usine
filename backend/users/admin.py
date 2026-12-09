# importe admin pour déclarer des tables dans l'interface d'administration Django
from django.contrib import admin
# importe UserAdmin, l'écran d'administration d'utilisateur fourni par Django
from django.contrib.auth.admin import UserAdmin

# importe la table User
from .models import User


# dit à Django d'afficher la table User dans l'administration avec la classe ci-dessous
@admin.register(User)
# crée un écran d'administration qui s'appelle CustomUserAdmin et qui hérite de UserAdmin
class CustomUserAdmin(UserAdmin):
    # dit quelles colonnes afficher dans la liste des utilisateurs
    list_display = ('email', 'username', 'role', 'is_active')
    # dit d'ajouter des filtres sur le rôle et l'état actif
    list_filter = ('role', 'is_active')
    # dit de trier la liste par email
    ordering = ('email',)
    # ajoute une section "Rôle" au formulaire de modification
    fieldsets = UserAdmin.fieldsets + (('Rôle', {'fields': ('role',)}),)
    # ajoute l'email et le rôle au formulaire de création
    add_fieldsets = UserAdmin.add_fieldsets + (('Rôle', {'fields': ('email', 'role')}),)
