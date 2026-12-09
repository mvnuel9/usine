# importe BasePermission (modèle de permission DRF) et SAFE_METHODS (méthodes qui ne modifient rien : GET, HEAD, OPTIONS)
from rest_framework.permissions import BasePermission, SAFE_METHODS

# importe la table User pour utiliser ses constantes de rôle
from users.models import User


# crée une permission qui s'appelle IsAdminOrOwnerRespAtelier et qui hérite de BasePermission
class IsAdminOrOwnerRespAtelier(BasePermission):
    # crée une méthode appelée avant chaque requête, sans regarder un objet précis
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # POURQUOI : en lecture, tout le personnel de l'usine peut consulter les ateliers et les lignes
        # autorise toute requête en lecture seule
        if request.method in SAFE_METHODS:
            return True
        # POURQUOI : un opérateur ou un responsable d'équipe ne modifie jamais un atelier, donc on les refuse dès ici sans chercher l'objet
        # pour une écriture, autorise seulement l'admin et les responsables d'atelier
        return u.role in (User.ADMIN, User.RESP_ATELIER)

    # crée une méthode appelée pour savoir si on peut modifier un objet précis (un atelier ou une ligne)
    def has_object_permission(self, request, view, obj):
        # autorise toute requête en lecture seule
        if request.method in SAFE_METHODS:
            return True
        # l'admin peut tout modifier
        if request.user.role == User.ADMIN:
            return True
        # POURQUOI : un objet Atelier a un responsable, une Ligne le trouve à travers son atelier ; getattr évite de dupliquer cette permission pour chaque modèle
        # cherche l'atelier concerné : l'objet lui-même s'il a un responsable, sinon l'atelier de la ligne
        atelier = obj if hasattr(obj, 'responsable') else obj.atelier
        # autorise seulement si l'utilisateur est le responsable de cet atelier
        return atelier.responsable == request.user
