# importe admin pour déclarer des tables dans l'interface d'administration Django
from django.contrib import admin

# importe les tables de l'application
from .models import Equipe, Operateur


# dit à Django d'afficher la table Equipe dans l'administration avec la classe ci-dessous
@admin.register(Equipe)
# crée un écran d'administration qui s'appelle EquipeAdmin
class EquipeAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des équipes
    list_display = ('numero', 'libelle', 'responsable')


# dit à Django d'afficher la table Operateur dans l'administration avec la classe ci-dessous
@admin.register(Operateur)
# crée un écran d'administration qui s'appelle OperateurAdmin
class OperateurAdmin(admin.ModelAdmin):
    # dit quelles colonnes afficher dans la liste des opérateurs
    list_display = ('matricule', 'nom', 'prenom', 'date_entree', 'equipe')
    # dit d'ajouter un filtre par équipe
    list_filter = ('equipe',)
    # dit d'ajouter une barre de recherche sur le matricule et le nom
    search_fields = ('matricule', 'nom', 'prenom')
