# importe transaction pour que plusieurs écritures réussissent ou échouent ensemble, et F pour calculer dans la base de données
from django.db import transaction
from django.db.models import F
# importe serializers de DRF pour transformer les objets en JSON et valider les données reçues
from rest_framework import serializers

# importe les tables de l'application
from .models import Achat, Fournisseur, Nomenclature, Piece


# crée un serializer qui s'appelle FournisseurSerializer et qui hérite de ModelSerializer
class FournisseurSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Fournisseur
        model = Fournisseur
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'code', 'raison_sociale', 'adresse', 'telephone']


# crée un serializer qui s'appelle PieceSerializer et qui hérite de ModelSerializer
class PieceSerializer(serializers.ModelSerializer):
    # POURQUOI : ce champ répond au cas « Signaler les pièces en rupture » ; il est calculé à chaque lecture, donc il ne peut jamais être périmé
    # crée un champ en_rupture en lecture seule, qui vaut vrai quand le stock est à 0
    en_rupture = serializers.SerializerMethodField()

    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Piece
        model = Piece
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'reference', 'libelle', 'prix_unitaire_ht', 'quantite_stock', 'en_rupture']

    # crée la méthode qui calcule le champ en_rupture
    # POURQUOI : l'indication de type (-> bool) dit à la documentation que ce champ est un booléen ; sans elle, il serait présenté comme du texte
    def get_en_rupture(self, obj) -> bool:
        # renvoie vrai si le stock est à 0
        return obj.quantite_stock == 0

    # crée une méthode qui vérifie l'ensemble des données reçues
    def validate(self, attrs):
        # POURQUOI : une fois la pièce créée, son stock ne change que par les achats (et plus tard par la maintenance) ; le modifier à la main fausserait l'historique
        # si on essaie de changer le stock d'une pièce qui existe déjà, renvoie une erreur
        if self.instance and 'quantite_stock' in attrs and attrs['quantite_stock'] != self.instance.quantite_stock:
            raise serializers.ValidationError(
                {'quantite_stock': "Le stock ne se modifie pas à la main : enregistrez un achat."})
        # renvoie les données validées
        return attrs


# crée un serializer qui s'appelle AchatSerializer et qui hérite de ModelSerializer
class AchatSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Achat
        model = Achat
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'piece', 'fournisseur', 'prix_achat', 'date_achat', 'quantite', 'enregistre_par']
        # dit que enregistre_par est en lecture seule (rempli par la vue)
        read_only_fields = ['enregistre_par']

    # crée une méthode appelée pour enregistrer un nouvel achat
    def create(self, validated_data):
        # POURQUOI : l'achat et la hausse du stock forment une seule opération ; avec transaction.atomic, si l'une échoue l'autre est annulée, donc le stock ne peut pas se décaler de l'historique
        # ouvre une transaction
        with transaction.atomic():
            # enregistre l'achat
            achat = super().create(validated_data)
            # POURQUOI : F('quantite_stock') fait le calcul dans la base de données ; si deux achats arrivent en même temps, aucun n'écrase l'autre, contrairement à lire le stock puis le réécrire
            # ajoute la quantité achetée au stock de la pièce
            Piece.objects.filter(pk=achat.piece_id).update(quantite_stock=F('quantite_stock') + achat.quantite)
        # renvoie l'achat créé
        return achat


# crée une aide qui dit si on peut atteindre la pièce cible en descendant dans les composants de la pièce de départ
def est_atteignable(depart_id, cible_id, exclure_pk=None):
    # prépare la liste des pièces à explorer et la liste de celles déjà vues
    a_voir, vues = [depart_id], set()
    # tant qu'il reste des pièces à explorer
    while a_voir:
        # prend la prochaine pièce
        courant = a_voir.pop()
        # si c'est la cible, on l'a trouvée
        if courant == cible_id:
            return True
        # si on l'a déjà explorée, passe à la suivante
        if courant in vues:
            continue
        # note qu'on l'a explorée
        vues.add(courant)
        # cherche ses composants (sans compter la ligne qu'on est en train de modifier)
        composants = Nomenclature.objects.filter(piece_composee_id=courant)
        if exclure_pk:
            composants = composants.exclude(pk=exclure_pk)
        # ajoute ses composants à la liste à explorer
        a_voir.extend(composants.values_list('piece_composant_id', flat=True))
    # la cible n'a pas été trouvée
    return False


# crée un serializer qui s'appelle NomenclatureSerializer et qui hérite de ModelSerializer
class NomenclatureSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Nomenclature
        model = Nomenclature
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'piece_composee', 'piece_composant', 'quantite']

    # crée une méthode qui vérifie l'ensemble des données reçues
    def validate(self, attrs):
        # récupère la pièce composée et le composant (ceux de l'objet existant si on ne les modifie pas)
        composee = attrs.get('piece_composee', getattr(self.instance, 'piece_composee', None))
        composant = attrs.get('piece_composant', getattr(self.instance, 'piece_composant', None))
        # si une pièce est composée d'elle-même, renvoie une erreur
        if composee == composant:
            raise serializers.ValidationError("Une pièce ne peut pas être composée d'elle-même.")
        # POURQUOI : si A contient B et B contient A (même indirectement via C), la composition tournerait en rond et on ne pourrait jamais la calculer ; on refuse dès qu'on voit que la pièce composée est déjà dans les composants du futur composant
        # si le composant contient déjà (directement ou non) la pièce composée, renvoie une erreur
        if est_atteignable(composant.id, composee.id, exclure_pk=self.instance.pk if self.instance else None):
            raise serializers.ValidationError("Cette composition crée une boucle (la pièce se contiendrait elle-même).")
        # renvoie les données validées
        return attrs
