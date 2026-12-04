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
        # dit que le champ responsable peut être absent de la requête (il est alors rempli dans validate)
        extra_kwargs = {'responsable': {'required': False}}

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
        # si c'est un admin
        if user.role == User.ADMIN:
            # POURQUOI : à la création, l'admin doit dire qui sera responsable, sinon l'atelier n'aurait personne alors que l'énoncé en exige un
            # si c'est une création sans responsable, renvoie une erreur
            if not self.instance and 'responsable' not in attrs:
                raise serializers.ValidationError({'responsable': "Ce champ est obligatoire."})
        # sinon (responsable d'atelier)
        else:
            # cherche le responsable autorisé : celui de l'atelier existant, ou lui-même s'il crée un atelier
            autorise = self.instance.responsable if self.instance else user
            # POURQUOI : un responsable crée et modifie ses propres ateliers mais ne peut ni en nommer un autre ni céder le sien ; seul l'admin nomme les responsables
            # si le responsable envoyé n'est pas le responsable autorisé, renvoie une erreur
            if 'responsable' in attrs and attrs['responsable'] != autorise:
                raise serializers.ValidationError({'responsable': "Seul un admin peut changer le responsable."})
            # POURQUOI : à la création, le responsable d'atelier n'a pas à se désigner lui-même, on le fait pour lui
            # à la création, place le responsable connecté comme responsable de l'atelier
            attrs.setdefault('responsable', autorise)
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
