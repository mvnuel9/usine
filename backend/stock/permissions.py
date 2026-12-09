# importe BasePermission (modèle de permission DRF) et SAFE_METHODS (méthodes qui ne modifient rien : GET, HEAD, OPTIONS)
from rest_framework.permissions import BasePermission, SAFE_METHODS

# importe la table User pour utiliser ses constantes de rôle
from users.models import User

# crée la liste des rôles qui peuvent consulter le stock : tout le personnel
ROLES_LECTURE = (User.ADMIN, User.RESP_ATELIER, User.RESP_EQUIPE, User.OPERATEUR, User.GESTIONNAIRE)
# POURQUOI : d'après le diagramme « Gestion d'approvisionnement des pièces », seul le gestionnaire des stocks enregistre les achats et gère les fournisseurs (l'admin garde tous les droits)
# crée la liste des rôles qui peuvent écrire dans le stock
ROLES_ECRITURE = (User.ADMIN, User.GESTIONNAIRE)


# crée une permission qui s'appelle IsGestionnaireOrReadOnly et qui hérite de BasePermission
class IsGestionnaireOrReadOnly(BasePermission):
    # crée une méthode appelée avant chaque requête
    def has_permission(self, request, view):
        # récupère l'utilisateur qui fait la requête
        u = request.user
        # si l'utilisateur n'est pas connecté, refuse
        if not (u and u.is_authenticated):
            return False
        # en lecture seule, autorise tout le personnel ; en écriture, autorise seulement l'admin et le gestionnaire des stocks
        return u.role in (ROLES_LECTURE if request.method in SAFE_METHODS else ROLES_ECRITURE)
