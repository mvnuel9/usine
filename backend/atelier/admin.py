# importe admin pour déclarer des tables dans l'interface d'administration Django
from django.contrib import admin

# importe les tables de l'application
from .models import Atelier, Ligne


# dit à Django d'afficher la table Atelier dans l'administration avec la classe ci-dessous
@admin.register(Atelier)
# crée un écran d'administration qui s'appelle AtelierAdmin
class AtelierAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des ateliers
    list_display = ('numero', 'libelle', 'responsable')


# dit à Django d'afficher la table Ligne dans l'administration avec la classe ci-dessous
@admin.register(Ligne)
# crée un écran d'administration qui s'appelle LigneAdmin
class LigneAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des lignes
    list_display = ('numero', 'nb_operateurs', 'atelier')
    # dit d'ajouter un filtre par atelier
    list_filter = ('atelier',)
