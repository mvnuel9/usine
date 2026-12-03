# importe serializers de DRF pour transformer les objets en JSON et valider les données reçues
from rest_framework import serializers

# importe la table User et les tables de l'application
from users.models import User
from .models import Atelier, Ligne


# crée un serializer qui s'appelle AtelierSerializer et qui hérite de ModelSerializer
class AtelierSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Atelier
        model = Atelier
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'numero', 'libelle', 'responsable']

    # crée une méthode qui vérifie le champ responsable
    def validate_responsable(self, value):
        # POURQUOI : limit_choices_to ne protège que les formulaires Django, pas l'API ; sans cette vérification on pourrait désigner un opérateur comme responsable d'atelier
        # si l'utilisateur choisi n'a pas le rôle responsable d'atelier, renvoie une erreur
        if value.role != User.RESP_ATELIER:
            raise serializers.ValidationError("Cet utilisateur n'a pas le rôle responsable d'atelier.")
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui vérifie l'ensemble des données reçues
    def validate(self, attrs):
        # récupère l'utilisateur qui fait la requête
        user = self.context['request'].user
        # POURQUOI : un responsable d'atelier peut modifier son atelier mais pas le céder à quelqu'un d'autre ; seul l'admin nomme les responsables
        # si ce n'est pas un admin et qu'il essaie de changer le responsable, renvoie une erreur
        if self.instance and 'responsable' in attrs and user.role != User.ADMIN \
                and attrs['responsable'] != self.instance.responsable:
            raise serializers.ValidationError({'responsable': "Seul un admin peut changer le responsable."})
        # renvoie les données validées
        return attrs


# crée un serializer qui s'appelle LigneSerializer et qui hérite de ModelSerializer
class LigneSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Ligne
        model = Ligne
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'numero', 'nb_operateurs', 'atelier']

    # crée une méthode qui vérifie le champ atelier
    def validate_atelier(self, value):
        # récupère l'utilisateur qui fait la requête
        user = self.context['request'].user
        # POURQUOI : sans cette vérification, un responsable pourrait créer une ligne dans l'atelier d'un autre, ou y déplacer l'une des siennes, car la permission par objet ne regarde que l'objet existant
        # si ce n'est pas un admin et que l'atelier choisi n'est pas le sien, renvoie une erreur
        if user.role != User.ADMIN and value.responsable != user:
            raise serializers.ValidationError("Vous n'êtes pas le responsable de cet atelier.")
        # sinon renvoie la valeur telle quelle
        return value
