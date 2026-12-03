# importe serializers de DRF pour transformer les objets en JSON et valider les données reçues
from rest_framework import serializers

# importe la table User et les tables de l'application
from users.models import User
from .models import Equipe, Operateur


# crée un serializer qui s'appelle EquipeSerializer et qui hérite de ModelSerializer
class EquipeSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Equipe
        model = Equipe
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'numero', 'libelle', 'responsable']

    # crée une méthode qui vérifie le champ responsable
    def validate_responsable(self, value):
        # POURQUOI : limit_choices_to ne protège que les formulaires Django, pas l'API
        # si l'utilisateur choisi n'a pas le rôle responsable d'équipe, renvoie une erreur
        if value.role != User.RESP_EQUIPE:
            raise serializers.ValidationError("Cet utilisateur n'a pas le rôle responsable d'équipe.")
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui vérifie l'ensemble des données reçues
    def validate(self, attrs):
        # récupère l'utilisateur qui fait la requête
        user = self.context['request'].user
        # POURQUOI : seul l'admin nomme les responsables, sinon un responsable pourrait céder son équipe à n'importe qui
        # si ce n'est pas un admin et qu'il essaie de changer le responsable, renvoie une erreur
        if self.instance and 'responsable' in attrs and user.role != User.ADMIN \
                and attrs['responsable'] != self.instance.responsable:
            raise serializers.ValidationError({'responsable': "Seul un admin peut changer le responsable."})
        # renvoie les données validées
        return attrs


# crée un serializer qui s'appelle OperateurSerializer et qui hérite de ModelSerializer
class OperateurSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Operateur
        model = Operateur
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'matricule', 'nom', 'prenom', 'date_entree', 'equipe', 'user']

    # crée une méthode qui vérifie le champ user
    def validate_user(self, value):
        # POURQUOI : sans ce lien, on pourrait rattacher à un opérateur un compte admin ou responsable, et brouiller les rôles
        # si un compte est donné mais n'a pas le rôle opérateur, renvoie une erreur
        if value is not None and value.role != User.OPERATEUR:
            raise serializers.ValidationError("Ce compte n'a pas le rôle opérateur.")
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui vérifie le champ equipe
    def validate_equipe(self, value):
        # récupère l'utilisateur qui fait la requête
        user = self.context['request'].user
        # POURQUOI : sans cette vérification, un responsable pourrait ajouter un opérateur dans l'équipe d'un autre ou y déplacer l'un des siens
        # si ce n'est pas un admin et que l'équipe choisie n'est pas la sienne, renvoie une erreur
        if user.role != User.ADMIN and value.responsable != user:
            raise serializers.ValidationError("Vous n'êtes pas le responsable de cette équipe.")
        # sinon renvoie la valeur telle quelle
        return value
