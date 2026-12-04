# importe le module uuid pour générer des identifiants uniques
import uuid

# importe AbstractUser (utilisateur Django de base) et BaseUserManager (gestionnaire de base des utilisateurs)
from django.contrib.auth.models import AbstractUser, BaseUserManager
# importe models pour déclarer les tables et les champs
from django.db import models


# crée un gestionnaire d'utilisateurs qui s'appelle UserManager et qui hérite de BaseUserManager
class UserManager(BaseUserManager):
    # demande à Django d'enregistrer ce gestionnaire dans les migrations
    use_in_migrations = True

    # crée une méthode interne qui reçoit un email, un username, un mot de passe et des champs en plus
    def _create_user(self, email, username, password, **extra):
        # si l'email est vide, arrête tout et renvoie une erreur
        if not email:
            raise ValueError("L'email est obligatoire")
        # nettoie l'email (met le domaine en minuscules)
        email = self.normalize_email(email)
        # prépare un nouvel utilisateur avec l'email, le username et les champs en plus
        user = self.model(email=email, username=username, **extra)
        # hache le mot de passe pour ne jamais le stocker en clair
        # POURQUOI : si la base fuite, les mots de passe restent illisibles ; on ne peut pas les retrouver, seulement les comparer
        user.set_password(password)
        # enregistre l'utilisateur dans la base de données
        user.save(using=self._db)
        # renvoie l'utilisateur créé
        return user

    # crée une méthode qui fabrique un utilisateur normal (mot de passe facultatif)
    def create_user(self, email, username, password=None, **extra):
        # par défaut, l'utilisateur n'a pas accès à l'admin Django
        extra.setdefault('is_staff', False)
        # par défaut, l'utilisateur n'est pas superutilisateur
        extra.setdefault('is_superuser', False)
        # appelle la méthode interne pour le créer
        return self._create_user(email, username, password, **extra)

    # crée une méthode qui fabrique un superutilisateur
    def create_superuser(self, email, username, password=None, **extra):
        # donne l'accès à l'admin Django
        extra.setdefault('is_staff', True)
        # donne tous les droits Django
        extra.setdefault('is_superuser', True)
        # lui donne aussi le rôle métier admin
        # POURQUOI : is_superuser ne concerne que l'admin Django ; nos permissions lisent le champ role, donc sans cette ligne le superutilisateur serait refusé par notre API
        extra.setdefault('role', User.ADMIN)
        # appelle la méthode interne pour le créer
        return self._create_user(email, username, password, **extra)


# crée une table qui s'appelle User et qui prend en paramètre AbstractUser
class User(AbstractUser):
    # POURQUOI : les rôles viennent de l'énoncé (un responsable par atelier, un responsable par équipe, des opérateurs) ; il n'y a pas de client, donc pas de rôle client
    # POURQUOI : on utilise des constantes (User.ADMIN) plutôt que le texte 'admin' partout, car une faute de frappe dans un texte ne produit aucune erreur
    # crée une constante pour le rôle administrateur, dont la valeur stockée est 'admin'
    ADMIN = 'admin'
    # crée une constante pour le rôle responsable d'atelier, dont la valeur stockée est 'responsable_atelier'
    RESP_ATELIER = 'responsable_atelier'
    # crée une constante pour le rôle responsable d'équipe, dont la valeur stockée est 'responsable_equipe'
    RESP_EQUIPE = 'responsable_equipe'
    # crée une constante pour le rôle opérateur, dont la valeur stockée est 'operateur'
    OPERATEUR = 'operateur'
    # POURQUOI : le diagramme « Gestion d'approvisionnement des pièces » montre un acteur « Gestionnaire des stocks » qui enregistre les achats et suit le stock ; il n'est ni un responsable ni un opérateur, donc il a son propre rôle
    # crée une constante pour le rôle gestionnaire des stocks, dont la valeur stockée est 'gestionnaire_stock'
    GESTIONNAIRE = 'gestionnaire_stock'
    # crée la liste des choix possibles pour le rôle, sous la forme (valeur stockée, texte affiché)
    ROLES = [
        (ADMIN, 'Administrateur'),
        (RESP_ATELIER, "Responsable d'atelier"),
        (RESP_EQUIPE, "Responsable d'équipe"),
        (OPERATEUR, 'Opérateur'),
        (GESTIONNAIRE, 'Gestionnaire des stocks'),
    ]

    # POURQUOI : un UUID plutôt qu'un numéro (1, 2, 3...) car on ne peut pas deviner l'id d'un autre compte en changeant le chiffre dans l'URL
    # crée un champ id qui sera un champ UUID et qui sera une clé primaire, qui aura un format d'écriture uuid4 et qui n'est pas modifiable
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # crée un champ email qui sera un champ email et qui doit être unique (deux comptes ne peuvent pas avoir le même)
    email = models.EmailField(unique=True)
    # crée un champ username qui sera un texte de 150 caractères maximum et qui doit être unique
    username = models.CharField(max_length=150, unique=True)
    # POURQUOI : le rôle par défaut est operateur, le moins puissant ; si on oublie de préciser, on ne donne jamais trop de droits par accident
    # crée un champ role qui sera un texte de 30 caractères maximum, limité aux choix de ROLES, et qui vaut operateur si on ne précise rien
    role = models.CharField(max_length=30, choices=ROLES, default=OPERATEUR)

    # POURQUOI : on se connecte avec l'email car il est unique et plus facile à retenir qu'un identifiant
    # dit à Django que l'identifiant de connexion est l'email et non le username
    USERNAME_FIELD = 'email'
    # dit à Django de demander aussi le username lors de la création d'un superutilisateur
    REQUIRED_FIELDS = ['username']

    # dit à la table User d'utiliser UserManager pour créer ses utilisateurs
    objects = UserManager()

    # dit que, quand on affiche un utilisateur, on montre son email
    def __str__(self):
        return self.email
