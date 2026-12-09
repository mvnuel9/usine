# importe admin pour déclarer des tables dans l'interface d'administration Django
from django.contrib import admin

# importe les tables de l'application
from .models import Incident, LotProduction, Produit, TypeIncident


# dit à Django d'afficher la table Produit dans l'administration avec la classe ci-dessous
@admin.register(Produit)
# crée un écran d'administration qui s'appelle ProduitAdmin
class ProduitAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des produits
    list_display = ('reference', 'designation', 'prix_vente', 'quantite_stock')
    # dit d'ajouter une barre de recherche sur la référence et la désignation
    search_fields = ('reference', 'designation')


# dit à Django d'afficher la table TypeIncident dans l'administration avec la classe ci-dessous
@admin.register(TypeIncident)
# crée un écran d'administration qui s'appelle TypeIncidentAdmin
class TypeIncidentAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des types d'incident
    list_display = ('code', 'libelle')


# dit à Django d'afficher la table LotProduction dans l'administration avec la classe ci-dessous
@admin.register(LotProduction)
# crée un écran d'administration qui s'appelle LotAdmin
class LotAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des lots
    list_display = ('numero', 'date_production', 'ligne', 'produit')
    # dit d'ajouter des filtres sur la date, la ligne et le produit
    list_filter = ('date_production', 'ligne', 'produit')


# dit à Django d'afficher la table Incident dans l'administration avec la classe ci-dessous
@admin.register(Incident)
# crée un écran d'administration qui s'appelle IncidentAdmin
class IncidentAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des incidents
    list_display = ('numero', 'lot', 'type_incident', 'temps_arret')
    # dit d'ajouter un filtre sur le type d'incident
    list_filter = ('type_incident',)
