# importe BasePermission (modèle de permission DRF) et SAFE_METHODS (méthodes qui ne modifient rien : GET, HEAD, OPTIONS)
from rest_framework.permissions import BasePermission, SAFE_METHODS

# importe la table User pour utiliser ses constantes de rôle
from users.models import User

# crée la liste des rôles qui peuvent consulter les machines et les maintenances : tout le personnel
ROLES_LECTURE = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE, User.OPERATEUR, User.GESTIONNAIRE)
# POURQUOI : les machines font partie des lignes d'un atelier, donc seuls l'admin et les responsables d'atelier les gèrent
# crée la liste des rôles qui gèrent les machines
ROLES_MACHINE = (User.ADMIN, User.RESP_ATELIER)
# POURQUOI : l'énoncé dit que ce sont les opérateurs qui notent la maintenance ; les responsables doivent aussi pouvoir en saisir ; le gestionnaire des stocks consulte seulement
# crée la liste des rôles qui saisissent les maintenances
ROLES_MAINTENANCE = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE, User.OPERATEUR)


# crée une permission qui s'appelle MachinePermission et qui hérite de BasePermission
class MachinePermission(BasePermission):
    # crée une méthode appelée avant chaque requête, sans regarder un objet précis
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # en lecture seule, autorise tout le personnel ; en écriture, autorise l'admin et les responsables d'atelier
        return u.role in (ROLES_LECTURE if request.method in SAFE_METHODS else ROLES_MACHINE)

    # crée une méthode appelée pour savoir si on peut modifier une machine précise
    def has_object_permission(self, request, view, obj):
        # autorise toute requête en lecture seule, et l'admin
        if request.method in SAFE_METHODS or request.user.role == User.ADMIN:
            return True
        # autorise seulement le responsable de l'atelier de la ligne de la machine
        return obj.ligne.atelier.responsable == request.user


# crée une permission qui s'appelle MaintenancePermission et qui hérite de BasePermission
class MaintenancePermission(BasePermission):
    # crée une méthode appelée avant chaque requête, sans regarder un objet précis
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # en lecture seule, autorise tout le personnel ; en écriture, autorise les rôles de saisie
        return u.role in (ROLES_LECTURE if request.method in SAFE_METHODS else ROLES_MAINTENANCE)

    # crée une méthode appelée pour savoir si on peut modifier une maintenance précise
    def has_object_permission(self, request, view, obj):
        # autorise toute requête en lecture seule, et l'admin
        if request.method in SAFE_METHODS or request.user.role == User.ADMIN:
            return True
        # POURQUOI : un opérateur ne corrige que ce qu'il a noté lui-même
        # autorise l'auteur de la maintenance
        if obj.cree_par == request.user:
            return True
        # autorise le responsable de l'atelier de la ligne de la machine
        return request.user.role == User.RESP_ATELIER and obj.machine.ligne.atelier.responsable == request.user
