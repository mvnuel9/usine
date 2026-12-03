# importe BasePermission (modèle de permission DRF) et SAFE_METHODS (méthodes qui ne modifient rien : GET, HEAD, OPTIONS)
from rest_framework.permissions import BasePermission, SAFE_METHODS

# importe la table User pour utiliser ses constantes de rôle
from users.models import User


# crée une permission qui s'appelle IsAdminOrOwnerRespEquipe et qui hérite de BasePermission
class IsAdminOrOwnerRespEquipe(BasePermission):
    # crée une méthode appelée avant chaque requête, sans regarder un objet précis
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # autorise toute requête en lecture seule
        if request.method in SAFE_METHODS:
            return True
        # pour une écriture, autorise seulement l'admin et les responsables d'équipe
        return u.role in (User.ADMIN, User.RESP_EQUIPE)

    # crée une méthode appelée pour savoir si on peut modifier un objet précis (une équipe ou un opérateur)
    def has_object_permission(self, request, view, obj):
        # autorise toute requête en lecture seule
        if request.method in SAFE_METHODS:
            return True
        # l'admin peut tout modifier
        if request.user.role == User.ADMIN:
            return True
        # cherche l'équipe concernée : l'objet lui-même s'il a un responsable, sinon l'équipe de l'opérateur
        equipe = obj if hasattr(obj, 'responsable') else obj.equipe
        # autorise seulement si l'utilisateur est le responsable de cette équipe
        return equipe.responsable == request.user
