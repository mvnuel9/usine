# importe admin pour déclarer des tables dans l'interface d'administration Django
from django.contrib import admin

# importe les tables de l'application
from .models import Achat, Fournisseur, Nomenclature, Piece


# dit à Django d'afficher la table Fournisseur dans l'administration avec la classe ci-dessous
@admin.register(Fournisseur)
# crée un écran d'administration qui s'appelle FournisseurAdmin
class FournisseurAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des fournisseurs
    list_display = ('code', 'raison_sociale', 'telephone')
    # dit d'ajouter une barre de recherche sur le code et la raison sociale
    search_fields = ('code', 'raison_sociale')


# dit à Django d'afficher la table Piece dans l'administration avec la classe ci-dessous
@admin.register(Piece)
# crée un écran d'administration qui s'appelle PieceAdmin
class PieceAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des pièces
    list_display = ('reference', 'libelle', 'prix_unitaire_ht', 'quantite_stock')
    # dit d'ajouter une barre de recherche sur la référence et le libellé
    search_fields = ('reference', 'libelle')


# dit à Django d'afficher la table Achat dans l'administration avec la classe ci-dessous
@admin.register(Achat)
# crée un écran d'administration qui s'appelle AchatAdmin
class AchatAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des achats
    list_display = ('piece', 'fournisseur', 'prix_achat', 'quantite', 'date_achat')
    # dit d'ajouter des filtres sur la date et le fournisseur
    list_filter = ('date_achat', 'fournisseur')


# dit à Django d'afficher la table Nomenclature dans l'administration avec la classe ci-dessous
@admin.register(Nomenclature)
# crée un écran d'administration qui s'appelle NomenclatureAdmin
class NomenclatureAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des compositions
    list_display = ('piece_composee', 'piece_composant', 'quantite')
