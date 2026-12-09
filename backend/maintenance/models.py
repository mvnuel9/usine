# importe MinValueValidator pour imposer une valeur minimale
from django.core.validators import MinValueValidator
# importe models pour déclarer les tables et les champs
from django.db import models

# importe les tables des autres applications auxquelles la maintenance est reliée
from atelier.models import Ligne
from equipe.models import Operateur
from stock.models import Piece
from users.models import User


# POURQUOI : la maintenance doit pouvoir dire si une machine est à retirer pour vieillesse ou complètement morte, donc on garde son état dans une liste de choix fixe, comme les rôles des utilisateurs
# crée la liste des états possibles d'une machine, sous la forme (valeur stockée, texte affiché)
ETATS_MACHINE = [
    ('en_service', 'En service'),
    ('a_retirer', 'À retirer'),
    ('hors_service', 'Hors service'),
]


# crée une table qui s'appelle Machine et qui prend en paramètre models.Model
class Machine(models.Model):
    # POURQUOI : l'énoncé ne donne aucune information sur une machine à part sa ligne ; on ajoute un code unique pour l'identifier (comme les autres éléments de l'énoncé) et une désignation pour la reconnaître, c'est un choix à valider
    # crée un champ code qui sera un texte de 30 caractères maximum et qui doit être unique
    code = models.CharField(max_length=30, unique=True)
    # crée un champ designation qui sera un texte de 150 caractères maximum
    designation = models.CharField(max_length=150)
    # POURQUOI : la date de fabrication permet de calculer l'âge de la machine au moment de la maintenance, pour décider si elle doit être retirée pour vieillesse
    # crée un champ date_fabrication qui sera une date
    date_fabrication = models.DateField()
    # POURQUOI : le numéro de modèle est un texte et non un nombre, car un numéro de modèle de constructeur contient souvent des lettres et des tirets (ex. "XR-200B")
    # crée un champ numero_modele qui sera un texte de 50 caractères maximum
    numero_modele = models.CharField(max_length=50)
    # crée un champ etat qui sera un texte, limité aux choix de ETATS_MACHINE, et qui vaut en_service si on ne précise rien
    etat = models.CharField(max_length=20, choices=ETATS_MACHINE, default='en_service')
    # POURQUOI : « une machine n'appartient qu'à une seule ligne » alors qu'une ligne a plusieurs machines, donc la clé étrangère est du côté de la machine
    # crée un champ ligne qui sera une relation vers la table Ligne
    ligne = models.ForeignKey(
        Ligne,
        # POURQUOI : PROTECT empêche de supprimer une ligne qui a des machines, pour ne pas perdre par accident les machines et leur historique de maintenance
        # dit que la suppression de la ligne est refusée tant qu'elle a des machines
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les machines d'une ligne avec ligne.machines
        related_name='machines',
    )

    # dit à la table Machine de trier ses résultats par code
    class Meta:
        ordering = ['code']

    # dit que, quand on affiche une machine, on montre son code et sa désignation
    def __str__(self):
        return f"{self.code} - {self.designation}"


# crée une table qui s'appelle Maintenance et qui prend en paramètre models.Model
class Maintenance(models.Model):
    # crée un champ machine qui sera une relation vers la table Machine (la machine entretenue)
    machine = models.ForeignKey(
        Machine,
        # POURQUOI : PROTECT garde l'historique de maintenance d'une machine ; on ne peut pas supprimer une machine qui a déjà été entretenue
        # dit que la suppression de la machine est refusée tant qu'elle a des maintenances
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les maintenances d'une machine avec machine.maintenances
        related_name='maintenances',
    )
    # POURQUOI : c'est un DateTimeField et non un DateField, car l'énoncé demande « la date et l'heure de début de maintenance »
    # crée un champ debut qui sera une date avec l'heure (le début de la maintenance)
    debut = models.DateTimeField()
    # POURQUOI : la durée est en minutes dans un entier, comme le temps d'arrêt des incidents, ce qui est simple à additionner ; l'énoncé ne donne pas d'unité, c'est un choix à valider
    # crée un champ duree qui sera un entier d'au moins 1 (la durée de la maintenance en minutes)
    duree = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    # POURQUOI : c'est pendant la maintenance qu'on constate si la machine est usée ou morte ; ce champ garde le verdict de cette intervention, et la vue le recopie sur l'état de la machine
    # crée un champ etat_constate qui sera un texte, limité aux choix de ETATS_MACHINE, et qui peut rester vide (aucun changement d'état)
    etat_constate = models.CharField(max_length=20, choices=ETATS_MACHINE, blank=True, default='')
    # POURQUOI : « la maintenance est effectuée par un ou plusieurs opérateurs » et un opérateur fait plusieurs maintenances : relation plusieurs-à-plusieurs
    # crée un champ operateurs qui sera une relation plusieurs-à-plusieurs vers la table Operateur
    operateurs = models.ManyToManyField(
        Operateur,
        # dit qu'on peut retrouver les maintenances d'un opérateur avec operateur.maintenances
        related_name='maintenances',
    )
    # POURQUOI : « les pièces peuvent être consommées » (peut-être aucune), et la table PieceConsommee garde en plus la quantité de chaque pièce
    # crée un champ pieces qui sera une relation plusieurs-à-plusieurs vers la table Piece, à travers la table PieceConsommee
    pieces = models.ManyToManyField(
        Piece,
        # dit que la table intermédiaire est PieceConsommee
        through='PieceConsommee',
        # dit qu'on peut retrouver les maintenances d'une pièce avec piece.maintenances
        related_name='maintenances',
    )
    # POURQUOI : on garde qui a noté la maintenance, pour qu'un opérateur ne puisse modifier que ce qu'il a saisi lui-même
    # crée un champ cree_par qui sera une relation vers la table User
    cree_par = models.ForeignKey(
        User,
        # dit que si le compte est supprimé, la maintenance est gardée mais sans auteur
        on_delete=models.SET_NULL,
        # dit que le champ peut rester vide dans la base de données
        null=True,
        # dit que le champ ne se remplit pas à la main : c'est la vue qui le remplit
        editable=False,
        # dit qu'on peut retrouver les maintenances saisies par un utilisateur avec user.maintenances_saisies
        related_name='maintenances_saisies',
    )

    # dit à la table Maintenance de trier ses résultats de la plus récente à la plus ancienne
    class Meta:
        ordering = ['-debut']

    # dit que, quand on affiche une maintenance, on montre la machine et la date
    def __str__(self):
        return f"Maintenance de {self.machine} le {self.debut:%d/%m/%Y %H:%M}"


# crée une table qui s'appelle PieceConsommee et qui prend en paramètre models.Model
class PieceConsommee(models.Model):
    # crée un champ maintenance qui sera une relation vers la table Maintenance
    maintenance = models.ForeignKey(
        Maintenance,
        # POURQUOI : si la maintenance est supprimée, ses lignes de pièces n'ont plus de sens, donc elles disparaissent avec elle (CASCADE)
        # dit que la suppression de la maintenance supprime ses lignes de pièces consommées
        on_delete=models.CASCADE,
        # dit qu'on peut retrouver les pièces d'une maintenance avec maintenance.pieces_consommees
        related_name='pieces_consommees',
    )
    # crée un champ piece qui sera une relation vers la table Piece (la pièce utilisée)
    piece = models.ForeignKey(
        Piece,
        # dit que la suppression de la pièce est refusée tant qu'elle a été consommée dans une maintenance
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les consommations d'une pièce avec piece.consommations
        related_name='consommations',
    )
    # crée un champ quantite qui sera un entier d'au moins 1 (le nombre d'exemplaires consommés)
    quantite = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    # configure la table
    class Meta:
        # POURQUOI : sans cette règle, la même pièce pourrait être notée deux fois sur une maintenance avec deux quantités, et le stock se décompterait de façon confuse
        # dit qu'une même pièce ne peut apparaître qu'une fois par maintenance
        constraints = [
            models.UniqueConstraint(fields=['maintenance', 'piece'], name='piece_consommee_unique'),
        ]

    # dit que, quand on affiche une ligne de pièce consommée, on montre la quantité et la pièce
    def __str__(self):
        return f"{self.quantite} x {self.piece}"
