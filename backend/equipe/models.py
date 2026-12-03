# importe models pour déclarer les tables et les champs
from django.db import models

# importe la table User, pour relier une équipe à son responsable et un opérateur à son compte
from users.models import User


# crée une table qui s'appelle Equipe et qui prend en paramètre models.Model
class Equipe(models.Model):
    # crée un champ numero qui sera un entier positif et qui doit être unique (c'est l'identifiant d'équipe donné par l'énoncé)
    numero = models.PositiveIntegerField(unique=True)
    # crée un champ libelle qui sera un texte de 100 caractères maximum
    libelle = models.CharField(max_length=100)
    # POURQUOI : l'énoncé dit qu'une équipe n'a qu'un seul collaborateur responsable ; on le relie à un compte User ayant le rôle responsable d'équipe, ce qui lui donne ses droits sans table supplémentaire
    # crée un champ responsable qui sera une relation vers la table User (une équipe a un seul responsable)
    responsable = models.ForeignKey(
        User,
        # dit que la suppression de l'utilisateur est refusée tant qu'il est responsable d'une équipe
        on_delete=models.PROTECT,
        # dit que seuls les utilisateurs dont le rôle est responsable_equipe sont proposés
        limit_choices_to={'role': User.RESP_EQUIPE},
        # dit qu'on peut retrouver les équipes d'un utilisateur avec user.equipes
        related_name='equipes',
    )

    # dit à la table Equipe de trier ses résultats par numéro
    class Meta:
        ordering = ['numero']

    # dit que, quand on affiche une équipe, on montre son numéro et son libellé
    def __str__(self):
        return f"{self.numero} - {self.libelle}"


# crée une table qui s'appelle Operateur et qui prend en paramètre models.Model
class Operateur(models.Model):
    # POURQUOI : le matricule est un texte et non un nombre, car un matricule d'entreprise peut contenir des lettres ou des zéros au début (ex. "OP-0042")
    # crée un champ matricule qui sera un texte de 20 caractères maximum et qui doit être unique (c'est l'identifiant de l'opérateur)
    matricule = models.CharField(max_length=20, unique=True)
    # crée un champ nom qui sera un texte de 100 caractères maximum
    nom = models.CharField(max_length=100)
    # crée un champ prenom qui sera un texte de 100 caractères maximum
    prenom = models.CharField(max_length=100)
    # crée un champ date_entree qui sera une date (la date d'entrée dans la société)
    date_entree = models.DateField()
    # crée un champ equipe qui sera une relation vers la table Equipe (un opérateur appartient à une seule équipe)
    equipe = models.ForeignKey(
        Equipe,
        # POURQUOI : PROTECT empêche de supprimer une équipe qui a encore des opérateurs, car chaque opérateur doit appartenir à une équipe
        # dit que la suppression de l'équipe est refusée tant qu'elle a des opérateurs
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les opérateurs d'une équipe avec equipe.operateurs
        related_name='operateurs',
    )
    # POURQUOI : un opérateur n'a pas forcément un compte pour se connecter, donc le lien est facultatif ; quand il en a un, c'est un lien un-pour-un, car un compte ne peut représenter qu'une seule personne
    # crée un champ user qui sera un lien un-pour-un facultatif vers la table User
    user = models.OneToOneField(
        User,
        # dit que si le compte est supprimé, l'opérateur est gardé mais sans compte
        on_delete=models.SET_NULL,
        # dit que le champ peut rester vide dans la base de données
        null=True,
        # dit que le champ peut rester vide dans les formulaires
        blank=True,
        # dit que seuls les utilisateurs dont le rôle est operateur sont proposés
        limit_choices_to={'role': User.OPERATEUR},
        # dit qu'on peut retrouver l'opérateur d'un compte avec user.operateur
        related_name='operateur',
    )

    # dit à la table Operateur de trier ses résultats par matricule
    class Meta:
        ordering = ['matricule']

    # dit que, quand on affiche un opérateur, on montre son matricule, son prénom et son nom
    def __str__(self):
        return f"{self.matricule} - {self.prenom} {self.nom}"
