# importe BasePermission (modèle de permission DRF) et SAFE_METHODS (méthodes qui ne modifient rien : GET, HEAD, OPTIONS)
from rest_framework.permissions import BasePermission, SAFE_METHODS

# importe la table User pour utiliser ses constantes de rôle
from .models import User


# crée une permission de base qui s'appelle HasRole et qui hérite de BasePermission
class HasRole(BasePermission):
    # crée une liste de rôles autorisés, vide par défaut (les classes filles la remplissent)
    roles = ()

    # crée une méthode appelée par DRF avant chaque requête pour savoir si on laisse passer
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # POURQUOI : on teste is_authenticated avant de lire role, car un visiteur non connecté n'a pas de champ role et ferait planter le code
        # autorise seulement si l'utilisateur existe, est connecté et a un rôle présent dans la liste roles
        return bool(u and u.is_authenticated and u.role in self.roles)


# crée une permission IsAdmin qui hérite de HasRole
class IsAdmin(HasRole):
    # autorise uniquement le rôle admin
    roles = (User.ADMIN,)


# crée une permission IsOperateur qui hérite de HasRole
class IsOperateur(HasRole):
    # autorise uniquement le rôle opérateur
    roles = (User.OPERATEUR,)


# crée une permission IsRespAtelier qui hérite de HasRole
class IsRespAtelier(HasRole):
    # autorise uniquement le rôle responsable d'atelier
    roles = (User.RESP_ATELIER,)


# crée une permission IsRespEquipe qui hérite de HasRole
class IsRespEquipe(HasRole):
    # autorise uniquement le rôle responsable d'équipe
    roles = (User.RESP_EQUIPE,)


# crée une permission IsGestionnaire qui hérite de HasRole
class IsGestionnaire(HasRole):
    # autorise uniquement le rôle gestionnaire des stocks
    roles = (User.GESTIONNAIRE,)


# crée une permission IsManager qui hérite de HasRole
class IsManager(HasRole):
    # autorise l'admin et les deux responsables
    roles = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE)


# POURQUOI : ces permissions sont écrites une seule fois ici pour être réutilisées sur toutes les futures vues (ateliers, lots, machines) au lieu de refaire des if partout
# crée une permission IsStaffProduction qui hérite de HasRole
class IsStaffProduction(HasRole):
    # autorise tous les rôles du personnel de l'usine
    roles = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE, User.OPERATEUR, User.GESTIONNAIRE)


# crée une permission IsAdminOrReadOnly qui hérite de BasePermission
class IsAdminOrReadOnly(BasePermission):
    # crée une méthode appelée avant chaque requête
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # autorise si la requête est en lecture seule, ou si l'utilisateur est admin
        return request.method in SAFE_METHODS or u.role == User.ADMIN


# crée une permission IsSelfOrAdmin qui hérite de BasePermission
class IsSelfOrAdmin(BasePermission):
    # crée une méthode appelée pour savoir si on peut agir sur un objet précis
    def has_object_permission(self, request, view, obj):
        # autorise si l'utilisateur est admin, ou si l'objet est son propre compte
        return request.user.role == User.ADMIN or obj == request.user
