# importe models pour déclarer les tables et les champs
from django.db import models

# importe la table User, pour relier un atelier à son responsable
from users.models import User


# crée une table qui s'appelle Atelier et qui prend en paramètre models.Model
class Atelier(models.Model):
    # crée un champ numero qui sera un entier positif et qui doit être unique (c'est l'identifiant d'atelier donné par l'énoncé)
    numero = models.PositiveIntegerField(unique=True)
    # crée un champ libelle qui sera un texte de 100 caractères maximum
    libelle = models.CharField(max_length=100)
    # POURQUOI : on relie à User plutôt que de recopier un nom, pour qu'il n'y ait qu'un seul endroit où modifier les informations du responsable
    # crée un champ responsable qui sera une relation vers la table User (un atelier a un seul responsable)
    responsable = models.ForeignKey(
        User,
        # POURQUOI : PROTECT empêche de supprimer un compte qui est encore responsable d'un atelier, sinon l'atelier se retrouverait sans responsable alors que l'énoncé en exige un
        # dit que la suppression de l'utilisateur est refusée tant qu'il est responsable d'un atelier
        on_delete=models.PROTECT,
        # POURQUOI : on ne peut choisir comme responsable qu'un compte ayant le rôle responsable d'atelier, donc un opérateur ne peut pas être désigné par erreur
        # dit que seuls les utilisateurs dont le rôle est responsable_atelier sont proposés
        limit_choices_to={'role': User.RESP_ATELIER},
        # dit qu'on peut retrouver les ateliers d'un utilisateur avec user.ateliers
        related_name='ateliers',
    )

    # dit à la table Atelier de trier ses résultats par numéro
    class Meta:
        ordering = ['numero']

    # dit que, quand on affiche un atelier, on montre son numéro et son libellé
    def __str__(self):
        return f"{self.numero} - {self.libelle}"


# crée une table qui s'appelle Ligne et qui prend en paramètre models.Model (une ligne de fabrication)
class Ligne(models.Model):
    # POURQUOI : le numéro est unique sur toute l'usine (pas seulement dans l'atelier), car un lot de production désigne sa ligne uniquement par son numéro de ligne
    # crée un champ numero qui sera un entier positif et qui doit être unique (c'est l'identifiant de la ligne donné par l'énoncé)
    numero = models.PositiveIntegerField(unique=True)
    # crée un champ nb_operateurs qui sera un entier positif (le nombre d'opérateurs nécessaires pour faire tourner la ligne)
    nb_operateurs = models.PositiveIntegerField()
    # POURQUOI : une ligne appartient à un seul atelier, alors qu'un atelier en a plusieurs (relation un-à-plusieurs), donc la clé étrangère se met du côté de la ligne
    # crée un champ atelier qui sera une relation vers la table Atelier
    atelier = models.ForeignKey(
        Atelier,
        # POURQUOI : PROTECT empêche de supprimer un atelier tant qu'il a des lignes, pour ne pas perdre par accident les lignes (et plus tard leurs machines et leurs lots)
        # dit que la suppression de l'atelier est refusée tant qu'il a des lignes
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les lignes d'un atelier avec atelier.lignes
        related_name='lignes',
    )

    # dit à la table Ligne de trier ses résultats par numéro
    class Meta:
        ordering = ['numero']

    # dit que, quand on affiche une ligne, on montre son numéro
    def __str__(self):
        return f"Ligne {self.numero}"
