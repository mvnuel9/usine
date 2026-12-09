# importe admin pour déclarer des tables dans l'interface d'administration Django
from django.contrib import admin

# importe les tables de l'application
from .models import Machine, Maintenance, PieceConsommee


# dit à Django d'afficher la table Machine dans l'administration avec la classe ci-dessous
@admin.register(Machine)
# crée un écran d'administration qui s'appelle MachineAdmin
class MachineAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des machines
    list_display = ('code', 'designation', 'numero_modele', 'date_fabrication', 'etat', 'ligne')
    # dit d'ajouter des filtres sur l'état et la ligne
    list_filter = ('etat', 'ligne')
    # dit d'ajouter une barre de recherche sur le code et la désignation
    search_fields = ('code', 'designation')


# crée un bloc qui permet d'éditer les pièces consommées directement dans la page d'une maintenance
class PieceConsommeeInline(admin.TabularInline):
    # dit qu'il travaille sur la table PieceConsommee
    model = PieceConsommee
    # dit de ne pas afficher de ligne vide en plus
    extra = 0


# dit à Django d'afficher la table Maintenance dans l'administration avec la classe ci-dessous
@admin.register(Maintenance)
# crée un écran d'administration qui s'appelle MaintenanceAdmin
class MaintenanceAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des maintenances
    list_display = ('machine', 'debut', 'duree', 'etat_constate')
    # dit d'ajouter un filtre sur le verdict
    list_filter = ('etat_constate',)
    # dit d'afficher les pièces consommées dans la page de la maintenance
    inlines = [PieceConsommeeInline]
