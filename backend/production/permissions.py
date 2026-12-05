# importe BasePermission (modèle de permission DRF) et SAFE_METHODS (méthodes qui ne modifient rien : GET, HEAD, OPTIONS)
from rest_framework.permissions import BasePermission, SAFE_METHODS

# importe la table User pour utiliser ses constantes de rôle
from users.models import User

# crée la liste des rôles qui peuvent consulter la production : tout le personnel
ROLES_LECTURE = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE, User.OPERATEUR, User.GESTIONNAIRE)
# crée la liste des rôles qui gèrent les produits et les types d'incident : l'admin et les responsables
ROLES_GESTION = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE)
# POURQUOI : le gestionnaire des stocks n'apparaît pas dans les diagrammes de production et d'incidents, donc il peut consulter mais pas saisir
# crée la liste des rôles qui saisissent les lots et les incidents
ROLES_SAISIE = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE, User.OPERATEUR)


# crée une permission qui s'appelle IsManagerOrReadOnly et qui hérite de BasePermission (pour les produits et les types d'incident)
class IsManagerOrReadOnly(BasePermission):
    # crée une méthode appelée avant chaque requête
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # en lecture seule, autorise tout le personnel ; en écriture, autorise seulement l'admin et les responsables
        return u.role in (ROLES_LECTURE if request.method in SAFE_METHODS else ROLES_GESTION)


# crée une permission qui s'appelle CanEditOwnOrOwnAtelier et qui hérite de BasePermission (pour les lots et les incidents)
class CanEditOwnOrOwnAtelier(BasePermission):
    # crée une méthode appelée avant chaque requête, sans regarder un objet précis
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # en lecture seule, autorise tout le personnel ; en écriture, autorise les rôles de saisie
        return u.role in (ROLES_LECTURE if request.method in SAFE_METHODS else ROLES_SAISIE)

    # crée une méthode appelée pour savoir si on peut modifier un objet précis (un lot ou un incident)
    def has_object_permission(self, request, view, obj):
        # autorise toute requête en lecture seule
        if request.method in SAFE_METHODS:
            return True
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # l'admin peut tout modifier
        if u.role == User.ADMIN:
            return True
        # cherche le lot concerné : l'objet lui-même s'il a un auteur cree_par, sinon le lot de l'incident
        lot = obj if hasattr(obj, 'cree_par') else obj.lot
        # cherche l'auteur : cree_par pour un lot, declare_par pour un incident
        auteur = obj.cree_par if hasattr(obj, 'cree_par') else obj.declare_par
        # POURQUOI : un opérateur ne corrige que ce qu'il a saisi lui-même, sinon il pourrait falsifier la production d'un collègue
        # autorise l'auteur de la saisie
        if auteur == u:
            return True
        # POURQUOI : le responsable d'atelier supervise les lignes de son atelier, il doit pouvoir corriger les saisies qui les concernent (diagramme « Gestion des incidents »)
        # autorise le responsable de l'atelier de la ligne du lot
        return u.role == User.RESP_ATELIER and lot.ligne.atelier.responsable == u
