# importe date pour calculer l'âge d'une machine
from datetime import date

# importe transaction pour que plusieurs écritures réussissent ou échouent ensemble, et F pour calculer dans la base de données
from django.db import transaction
from django.db.models import F
# importe serializers de DRF pour transformer les objets en JSON et valider les données reçues
from rest_framework import serializers

# importe la table User et les tables des applications
from stock.models import Piece
from users.models import User
from .models import Machine, Maintenance, PieceConsommee


# crée un serializer qui s'appelle MachineSerializer et qui hérite de ModelSerializer
class MachineSerializer(serializers.ModelSerializer):
    # POURQUOI : l'âge est calculé à chaque lecture à partir de la date de fabrication, donc il est toujours à jour sans qu'on ait à le saisir
    # crée un champ age_annees en lecture seule, qui donne l'âge de la machine en années
    age_annees = serializers.SerializerMethodField()

    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Machine
        model = Machine
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'code', 'designation', 'numero_modele', 'date_fabrication', 'age_annees', 'etat', 'ligne']

    # crée la méthode qui calcule le champ age_annees
    # POURQUOI : l'indication de type (-> int) dit à la documentation que ce champ est un entier ; sans elle, il serait présenté comme du texte
    def get_age_annees(self, obj) -> int:
        # récupère la date du jour et la date de fabrication
        aujourdhui, fab = date.today(), obj.date_fabrication
        # renvoie le nombre d'années complètes écoulées (on retire 1 si l'anniversaire n'est pas encore passé cette année)
        return aujourdhui.year - fab.year - ((aujourdhui.month, aujourdhui.day) < (fab.month, fab.day))

    # crée une méthode qui vérifie la date de fabrication
    def validate_date_fabrication(self, value):
        # si la date est dans le futur, renvoie une erreur
        if value > date.today():
            raise serializers.ValidationError("La date de fabrication ne peut pas être dans le futur.")
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui vérifie le champ ligne
    def validate_ligne(self, value):
        # récupère l'utilisateur qui fait la requête
        user = self.context['request'].user
        # POURQUOI : sans cette vérification, un responsable pourrait ajouter une machine dans l'atelier d'un autre, ou y déplacer l'une des siennes
        # si ce n'est pas un admin et que la ligne n'est pas dans son atelier, renvoie une erreur
        if user.role != User.ADMIN and value.atelier.responsable != user:
            raise serializers.ValidationError("Cette ligne n'appartient pas à votre atelier.")
        # sinon renvoie la valeur telle quelle
        return value


# crée un serializer qui s'appelle PieceConsommeeSerializer et qui hérite de ModelSerializer
class PieceConsommeeSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table PieceConsommee
        model = PieceConsommee
        # dit quels champs sont affichés et acceptés (la maintenance est connue par la vue qui contient ces lignes)
        fields = ['piece', 'quantite']


# crée un serializer qui s'appelle MaintenanceSerializer et qui hérite de ModelSerializer
class MaintenanceSerializer(serializers.ModelSerializer):
    # crée un champ pieces_consommees qui contient la liste des pièces utilisées ; il peut être absent (« des pièces peuvent être consommées »)
    pieces_consommees = PieceConsommeeSerializer(many=True, required=False)

    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Maintenance
        model = Maintenance
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'machine', 'debut', 'duree', 'operateurs', 'etat_constate', 'pieces_consommees', 'cree_par']
        # dit que cree_par est en lecture seule (rempli par la vue)
        read_only_fields = ['cree_par']

    # crée une méthode qui vérifie le champ operateurs
    def validate_operateurs(self, value):
        # POURQUOI : l'énoncé dit que la maintenance est effectuée par « un ou plusieurs opérateurs », donc au moins un
        # si la liste des opérateurs est vide, renvoie une erreur
        if not value:
            raise serializers.ValidationError("Une maintenance doit avoir au moins un opérateur.")
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui vérifie le champ pieces_consommees
    def validate_pieces_consommees(self, value):
        # récupère la liste des pièces citées
        pieces = [ligne['piece'].id for ligne in value]
        # POURQUOI : la même pièce citée deux fois ferait deux retraits de stock confus, il faut un seul retrait avec la quantité totale
        # si une pièce apparaît plusieurs fois, renvoie une erreur
        if len(pieces) != len(set(pieces)):
            raise serializers.ValidationError("Une même pièce ne peut apparaître qu'une fois.")
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui vérifie l'ensemble des données reçues
    def validate(self, attrs):
        # POURQUOI : les pièces ont déjà été retirées du stock à l'enregistrement ; les modifier après coup décalerait le stock, donc on les fige
        # si on essaie de changer les pièces d'une maintenance qui existe déjà, renvoie une erreur
        if self.instance and 'pieces_consommees' in attrs:
            raise serializers.ValidationError(
                {'pieces_consommees': "Les pièces consommées ne se modifient pas après l'enregistrement."})
        # renvoie les données validées
        return attrs

    # crée une méthode appelée pour enregistrer une nouvelle maintenance
    def create(self, validated_data):
        # sépare les pièces consommées et les opérateurs du reste des données
        pieces = validated_data.pop('pieces_consommees', [])
        operateurs = validated_data.pop('operateurs')
        # POURQUOI : la maintenance, ses pièces, la baisse du stock et le changement d'état de la machine forment une seule opération ; avec transaction.atomic, si l'une échoue (stock insuffisant par exemple) tout est annulé
        # ouvre une transaction
        with transaction.atomic():
            # enregistre la maintenance et ses opérateurs
            maintenance = Maintenance.objects.create(**validated_data)
            maintenance.operateurs.set(operateurs)
            # pour chaque pièce consommée
            for ligne in pieces:
                # POURQUOI : le filtre quantite_stock__gte dans la même requête que la baisse empêche un stock négatif, même si deux maintenances arrivent en même temps ; lire le stock puis le réécrire ne l'empêcherait pas
                # retire la quantité du stock, seulement s'il y en a assez
                retire = Piece.objects.filter(
                    pk=ligne['piece'].pk, quantite_stock__gte=ligne['quantite']
                ).update(quantite_stock=F('quantite_stock') - ligne['quantite'])
                # si rien n'a été retiré, le stock est insuffisant : renvoie une erreur, ce qui annule toute la transaction
                if not retire:
                    raise serializers.ValidationError(
                        {'pieces_consommees': f"Stock insuffisant pour la pièce {ligne['piece'].reference}."})
                # enregistre la ligne de pièce consommée
                PieceConsommee.objects.create(maintenance=maintenance, **ligne)
            # applique le verdict de la maintenance à la machine
            self.appliquer_etat(maintenance)
        # renvoie la maintenance créée
        return maintenance

    # crée une méthode appelée pour modifier une maintenance existante
    def update(self, instance, validated_data):
        # ouvre une transaction
        with transaction.atomic():
            # modifie la maintenance de la façon habituelle
            maintenance = super().update(instance, validated_data)
            # applique le verdict de la maintenance à la machine
            self.appliquer_etat(maintenance)
        # renvoie la maintenance modifiée
        return maintenance

    # crée une méthode qui recopie le verdict de la maintenance sur l'état de la machine
    def appliquer_etat(self, maintenance):
        # si un verdict a été donné (« à retirer » ou « hors service » par exemple)
        if maintenance.etat_constate:
            # recopie-le sur la machine
            Machine.objects.filter(pk=maintenance.machine_id).update(etat=maintenance.etat_constate)
