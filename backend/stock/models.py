# importe models pour déclarer les tables et les champs
from django.db import models
# importe MinValueValidator pour imposer une valeur minimale
from django.core.validators import MinValueValidator

# importe la table User, pour savoir qui a enregistré un achat
from users.models import User


# crée une table qui s'appelle Fournisseur et qui prend en paramètre models.Model
class Fournisseur(models.Model):
    # crée un champ code qui sera un texte de 20 caractères maximum et qui doit être unique (c'est l'identifiant du fournisseur donné par l'énoncé)
    code = models.CharField(max_length=20, unique=True)
    # crée un champ raison_sociale qui sera un texte de 150 caractères maximum
    raison_sociale = models.CharField(max_length=150)
    # crée un champ adresse qui sera un texte de 255 caractères maximum
    adresse = models.CharField(max_length=255)
    # POURQUOI : le téléphone est un texte et non un nombre, car un numéro peut commencer par 0 ou par + (ex. "+221 77 123 45 67") et on ne fait jamais de calcul dessus
    # crée un champ telephone qui sera un texte de 30 caractères maximum
    telephone = models.CharField(max_length=30)

    # dit à la table Fournisseur de trier ses résultats par code
    class Meta:
        ordering = ['code']

    # dit que, quand on affiche un fournisseur, on montre son code et sa raison sociale
    def __str__(self):
        return f"{self.code} - {self.raison_sociale}"


# crée une table qui s'appelle Piece et qui prend en paramètre models.Model
class Piece(models.Model):
    # crée un champ reference qui sera un texte de 30 caractères maximum et qui doit être unique (c'est l'identifiant de la pièce donné par l'énoncé)
    reference = models.CharField(max_length=30, unique=True)
    # crée un champ libelle qui sera un texte de 150 caractères maximum
    libelle = models.CharField(max_length=150)
    # POURQUOI : le prix est en FCFA, une monnaie sans centimes, donc un entier suffit
    # crée un champ prix_unitaire_ht qui sera un entier positif (le prix unitaire hors taxe en FCFA)
    prix_unitaire_ht = models.PositiveIntegerField()
    # POURQUOI : une pièce « en rupture » est une pièce dont le stock est à 0 ; l'énoncé ne donne pas de seuil d'alerte, donc on n'ajoute pas de champ pour cela
    # crée un champ quantite_stock qui sera un entier positif, et qui vaut 0 si on ne précise rien
    quantite_stock = models.PositiveIntegerField(default=0)
    # POURQUOI : « une pièce peut avoir un ou plusieurs fournisseurs » et un fournisseur fournit plusieurs pièces : relation plusieurs-à-plusieurs, passant par la table Achat qui garde en plus le prix et la date de chaque achat
    # crée un champ fournisseurs qui sera une relation plusieurs-à-plusieurs vers la table Fournisseur, à travers la table Achat
    fournisseurs = models.ManyToManyField(
        Fournisseur,
        # dit que la table intermédiaire est Achat
        through='Achat',
        # dit qu'on peut retrouver les pièces d'un fournisseur avec fournisseur.pieces
        related_name='pieces',
    )

    # dit à la table Piece de trier ses résultats par référence
    class Meta:
        ordering = ['reference']

    # dit que, quand on affiche une pièce, on montre sa référence et son libellé
    def __str__(self):
        return f"{self.reference} - {self.libelle}"


# crée une table qui s'appelle Achat et qui prend en paramètre models.Model
class Achat(models.Model):
    # crée un champ piece qui sera une relation vers la table Piece (la pièce achetée)
    piece = models.ForeignKey(
        Piece,
        # POURQUOI : PROTECT empêche de supprimer une pièce qui a un historique d'achats, car l'énoncé demande de mémoriser les prix et dates d'achat
        # dit que la suppression de la pièce est refusée tant qu'elle a des achats
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les achats d'une pièce avec piece.achats
        related_name='achats',
    )
    # crée un champ fournisseur qui sera une relation vers la table Fournisseur (celui qui a vendu la pièce)
    fournisseur = models.ForeignKey(
        Fournisseur,
        # dit que la suppression du fournisseur est refusée tant qu'il a des achats
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les achats d'un fournisseur avec fournisseur.achats
        related_name='achats',
    )
    # POURQUOI : le prix d'achat est gardé dans chaque achat et non sur la pièce, car il change d'un achat à l'autre et l'énoncé demande de mémoriser « les différents prix d'achat »
    # crée un champ prix_achat qui sera un entier positif (le prix d'achat unitaire en FCFA)
    prix_achat = models.PositiveIntegerField()
    # crée un champ date_achat qui sera une date
    date_achat = models.DateField()
    # POURQUOI : la quantité achetée n'est pas dans l'énoncé mais elle est nécessaire pour le cas « Mettre à jour le stock des pièces » du diagramme : sans elle, on ne saurait pas de combien augmenter le stock
    # crée un champ quantite qui sera un entier d'au moins 1 (le nombre de pièces achetées)
    quantite = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    # crée un champ enregistre_par qui sera une relation vers la table User (qui a saisi l'achat)
    enregistre_par = models.ForeignKey(
        User,
        # dit que si le compte est supprimé, l'achat est gardé mais sans auteur
        on_delete=models.SET_NULL,
        # dit que le champ peut rester vide dans la base de données
        null=True,
        # dit que le champ ne se remplit pas à la main : c'est la vue qui le remplit
        editable=False,
        # dit qu'on peut retrouver les achats saisis par un utilisateur avec user.achats_saisis
        related_name='achats_saisis',
    )

    # dit à la table Achat de trier ses résultats du plus récent au plus ancien
    class Meta:
        ordering = ['-date_achat', '-id']

    # dit que, quand on affiche un achat, on montre la pièce, le fournisseur et la date
    def __str__(self):
        return f"{self.piece} / {self.fournisseur} le {self.date_achat}"


# crée une table qui s'appelle Nomenclature et qui prend en paramètre models.Model
class Nomenclature(models.Model):
    # POURQUOI : « une pièce peut intervenir à un ou plusieurs exemplaires dans la composition d'une autre pièce » ; chaque ligne de cette table dit « la pièce composée contient N exemplaires de la pièce composant »
    # crée un champ piece_composee qui sera une relation vers la table Piece (la pièce qui en contient d'autres)
    piece_composee = models.ForeignKey(
        Piece,
        # dit que la suppression de la pièce est refusée tant qu'elle a une composition
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les composants d'une pièce avec piece.composants
        related_name='composants',
    )
    # crée un champ piece_composant qui sera une relation vers la table Piece (la pièce qui entre dans la composition)
    piece_composant = models.ForeignKey(
        Piece,
        # dit que la suppression de la pièce est refusée tant qu'elle entre dans la composition d'une autre
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les pièces qui contiennent celle-ci avec piece.utilisee_dans
        related_name='utilisee_dans',
    )
    # crée un champ quantite qui sera un entier d'au moins 1 (le nombre d'exemplaires du composant)
    quantite = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    # configure la table
    class Meta:
        # dit de trier par pièce composée puis par composant
        ordering = ['piece_composee', 'piece_composant']
        # dit quelles règles la base de données doit faire respecter
        constraints = [
            # POURQUOI : sans cette règle, on pourrait écrire deux fois la même composition avec deux quantités différentes
            # dit qu'un même couple (pièce composée, composant) ne peut exister qu'une fois
            models.UniqueConstraint(fields=['piece_composee', 'piece_composant'], name='nomenclature_unique'),
            # POURQUOI : une pièce ne peut pas être composée d'elle-même
            # dit qu'une pièce ne peut pas être son propre composant
            models.CheckConstraint(condition=~models.Q(piece_composee=models.F('piece_composant')), name='nomenclature_pas_soi_meme'),
        ]

    # dit que, quand on affiche une ligne de nomenclature, on montre la composition
    def __str__(self):
        return f"{self.piece_composee} contient {self.quantite} x {self.piece_composant}"
