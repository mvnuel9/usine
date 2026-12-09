# importe models pour déclarer les tables et les champs
from django.db import models

# importe les tables des autres applications auxquelles la production est reliée
from atelier.models import Ligne
from equipe.models import Operateur
from users.models import User


# crée une table qui s'appelle Produit et qui prend en paramètre models.Model
class Produit(models.Model):
    # crée un champ reference qui sera un texte de 30 caractères maximum et qui doit être unique (c'est l'identifiant du produit donné par l'énoncé)
    reference = models.CharField(max_length=30, unique=True)
    # crée un champ designation qui sera un texte de 150 caractères maximum
    designation = models.CharField(max_length=150)
    # POURQUOI : le prix est en FCFA, une monnaie sans centimes (ex. : boîte de thon à 500 FCFA), donc un entier suffit ; il évite aussi les erreurs d'arrondi des nombres à virgule
    # crée un champ prix_vente qui sera un entier positif (le prix de vente unitaire en FCFA)
    prix_vente = models.PositiveIntegerField()
    # crée un champ quantite_stock qui sera un entier positif, et qui vaut 0 si on ne précise rien
    quantite_stock = models.PositiveIntegerField(default=0)

    # dit à la table Produit de trier ses résultats par référence
    class Meta:
        ordering = ['reference']

    # dit que, quand on affiche un produit, on montre sa référence et sa désignation
    def __str__(self):
        return f"{self.reference} - {self.designation}"


# crée une table qui s'appelle LotProduction et qui prend en paramètre models.Model
class LotProduction(models.Model):
    # crée un champ numero qui sera un texte de 30 caractères maximum et qui doit être unique (« chaque lot de production est identifié » dans l'énoncé)
    numero = models.CharField(max_length=30, unique=True)
    # crée un champ date_production qui sera une date
    date_production = models.DateField()
    # POURQUOI : PROTECT empêche de supprimer une ligne ou un produit déjà utilisé par un lot, sinon l'historique de production serait perdu (cas « Consulter l'historique de production »)
    # crée un champ ligne qui sera une relation vers la table Ligne (la ligne de production qui a fabriqué le lot)
    ligne = models.ForeignKey(
        Ligne,
        # dit que la suppression de la ligne est refusée tant qu'elle a des lots
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les lots d'une ligne avec ligne.lots
        related_name='lots',
    )
    # crée un champ produit qui sera une relation vers la table Produit (le produit fabriqué)
    produit = models.ForeignKey(
        Produit,
        # dit que la suppression du produit est refusée tant qu'il a des lots
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les lots d'un produit avec produit.lots
        related_name='lots',
    )
    # POURQUOI : l'énoncé parle « du ou des ouvriers » ayant œuvré sur un lot, et un opérateur travaille sur plusieurs lots : c'est une relation plusieurs-à-plusieurs, Django crée seul la table intermédiaire
    # crée un champ ouvriers qui sera une relation plusieurs-à-plusieurs vers la table Operateur
    ouvriers = models.ManyToManyField(
        Operateur,
        # dit qu'on peut retrouver les lots d'un opérateur avec operateur.lots
        related_name='lots',
    )
    # POURQUOI : on garde qui a enregistré le lot, pour qu'un opérateur ne puisse modifier que ce qu'il a lui-même saisi
    # crée un champ cree_par qui sera une relation vers la table User
    cree_par = models.ForeignKey(
        User,
        # dit que si le compte est supprimé, le lot est gardé mais sans auteur
        on_delete=models.SET_NULL,
        # dit que le champ peut rester vide dans la base de données
        null=True,
        # dit que le champ ne se remplit pas à la main : c'est la vue qui le remplit
        editable=False,
        # dit qu'on peut retrouver les lots saisis par un utilisateur avec user.lots_saisis
        related_name='lots_saisis',
    )

    # dit à la table LotProduction de trier ses résultats du plus récent au plus ancien
    class Meta:
        ordering = ['-date_production', 'numero']

    # dit que, quand on affiche un lot, on montre son numéro
    def __str__(self):
        return f"Lot {self.numero}"


# crée une table qui s'appelle TypeIncident et qui prend en paramètre models.Model
class TypeIncident(models.Model):
    # crée un champ code qui sera un texte de 10 caractères maximum et qui doit être unique (« repéré par un code type » dans l'énoncé)
    code = models.CharField(max_length=10, unique=True)
    # crée un champ libelle qui sera un texte de 100 caractères maximum
    libelle = models.CharField(max_length=100)

    # dit à la table TypeIncident de trier ses résultats par code
    class Meta:
        ordering = ['code']

    # dit que, quand on affiche un type d'incident, on montre son code et son libellé
    def __str__(self):
        return f"{self.code} - {self.libelle}"


# crée une table qui s'appelle Incident et qui prend en paramètre models.Model
class Incident(models.Model):
    # crée un champ numero qui sera un entier positif et qui doit être unique (c'est l'identifiant d'incident donné par l'énoncé)
    numero = models.PositiveIntegerField(unique=True)
    # POURQUOI : un incident ne concerne qu'un et un seul lot, donc la clé étrangère est du côté de l'incident ; PROTECT empêche de supprimer un lot qui a des incidents
    # crée un champ lot qui sera une relation vers la table LotProduction
    lot = models.ForeignKey(
        LotProduction,
        # dit que la suppression du lot est refusée tant qu'il a des incidents
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les incidents d'un lot avec lot.incidents
        related_name='incidents',
    )
    # crée un champ type_incident qui sera une relation vers la table TypeIncident
    type_incident = models.ForeignKey(
        TypeIncident,
        # dit que la suppression du type est refusée tant qu'il a des incidents
        on_delete=models.PROTECT,
        # dit qu'on peut retrouver les incidents d'un type avec type_incident.incidents
        related_name='incidents',
    )
    # POURQUOI : le temps d'arrêt est stocké en minutes dans un entier, ce qui est simple à additionner pour faire des statistiques ; l'énoncé ne donne pas d'unité, c'est un choix à valider
    # crée un champ temps_arret qui sera un entier positif (la durée de l'arrêt en minutes)
    temps_arret = models.PositiveIntegerField()
    # crée un champ declare_par qui sera une relation vers la table User (qui a déclaré l'incident)
    declare_par = models.ForeignKey(
        User,
        # dit que si le compte est supprimé, l'incident est gardé mais sans auteur
        on_delete=models.SET_NULL,
        # dit que le champ peut rester vide dans la base de données
        null=True,
        # dit que le champ ne se remplit pas à la main : c'est la vue qui le remplit
        editable=False,
        # dit qu'on peut retrouver les incidents déclarés par un utilisateur avec user.incidents_declares
        related_name='incidents_declares',
    )

    # dit à la table Incident de trier ses résultats par numéro
    class Meta:
        ordering = ['numero']

    # dit que, quand on affiche un incident, on montre son numéro
    def __str__(self):
        return f"Incident {self.numero}"
