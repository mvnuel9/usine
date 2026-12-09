# importe la fonction qui vérifie la solidité d'un mot de passe selon les règles de settings
from django.contrib.auth.password_validation import validate_password
# importe serializers de DRF pour transformer les objets en JSON et valider les données reçues
from rest_framework import serializers

# importe la table User
from .models import User


# crée un serializer de lecture qui s'appelle UserSerializer et qui hérite de ModelSerializer
class UserSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table User
        model = User
        # dit quels champs sont affichés (jamais le mot de passe)
        # POURQUOI : on liste les champs un par un au lieu de tout afficher, pour ne pas exposer par erreur un champ sensible ajouté plus tard
        fields = ['id', 'email', 'username', 'role']
        # dit que tous ces champs sont en lecture seule
        # POURQUOI : on ne veut pas que ce serializer soit utilisé pour créer ou modifier un utilisateur, seulement pour le lire
        read_only_fields = fields


# crée un serializer de création de compte qui s'appelle UserCreateSerializer (utilisé uniquement par un admin)
class UserCreateSerializer(serializers.ModelSerializer):
    # crée un champ password qui est du texte, qu'on peut envoyer mais jamais renvoyer, et qui doit passer validate_password
    password = serializers.CharField(write_only=True, validators=[validate_password])

    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table User
        model = User
        # dit quels champs sont acceptés, avec le rôle choisi par l'admin
        fields = ['id', 'email', 'username', 'password', 'role']
        # dit que l'id est généré par le système et non fourni
        read_only_fields = ['id']

    # crée une méthode appelée pour enregistrer le nouveau compte
    # POURQUOI : on passe par create_user et non par un simple enregistrement, sinon le mot de passe serait stocké en clair
    def create(self, validated_data):
        # crée l'utilisateur avec create_user, qui hache le mot de passe, et le renvoie
        return User.objects.create_user(**validated_data)


# crée un serializer de modification par un admin qui s'appelle UserUpdateSerializer
class UserUpdateSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table User
        model = User
        # dit quels champs un admin peut modifier (pas le mot de passe)
        fields = ['email', 'username', 'role', 'is_active']


# crée un serializer de modification de son propre profil qui s'appelle ProfileUpdateSerializer
class ProfileUpdateSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table User
        model = User
        # dit quels champs l'utilisateur peut modifier lui-même (surtout pas le rôle)
        # POURQUOI : si role était ici, un opérateur pourrait s'envoyer role=admin et se promouvoir tout seul
        fields = ['email', 'username']


# crée un serializer de changement de mot de passe qui s'appelle PasswordChangeSerializer
class PasswordChangeSerializer(serializers.Serializer):
    # crée un champ old_password en texte, envoyé mais jamais renvoyé
    old_password = serializers.CharField(write_only=True)
    # crée un champ new_password en texte, envoyé mais jamais renvoyé, qui doit passer validate_password
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    # crée une méthode qui vérifie automatiquement le champ old_password
    def validate_old_password(self, value):
        # POURQUOI : on exige l'ancien mot de passe pour que quelqu'un qui a volé une session ouverte ne puisse pas prendre le contrôle du compte
        # si l'ancien mot de passe ne correspond pas à celui de l'utilisateur connecté, renvoie une erreur
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('Mot de passe actuel incorrect.')
        # sinon renvoie la valeur telle quelle
        return value

    # crée une méthode qui enregistre le nouveau mot de passe
    def save(self, **kwargs):
        # récupère l'utilisateur connecté
        user = self.context['request'].user
        # remplace son mot de passe par le nouveau, haché
        user.set_password(self.validated_data['new_password'])
        # enregistre l'utilisateur dans la base de données
        user.save()
        # renvoie l'utilisateur
        return user
