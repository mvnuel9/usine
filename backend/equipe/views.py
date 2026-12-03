# importe viewsets de DRF pour créer des vues qui font lister, créer, lire, modifier et supprimer
from rest_framework import viewsets

# importe le mixin qui transforme l'erreur de suppression protégée en message clair
from backend.mixins import ProtectedDeleteMixin
# importe les permissions de l'application users et de l'application equipe
from users.permissions import IsAdmin, IsStaffProduction
from .models import Equipe, Operateur
from .permissions import IsAdminOrOwnerRespEquipe
from .serializers import EquipeSerializer, OperateurSerializer


# crée une vue qui s'appelle EquipeViewSet et qui gère les équipes
class EquipeViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : toutes les équipes, avec leur responsable chargé d'avance
    queryset = Equipe.objects.select_related('responsable')
    # dit quel serializer elle utilise
    serializer_class = EquipeSerializer

    # crée une méthode qui choisit les permissions selon l'action demandée
    def get_permissions(self):
        # POURQUOI : créer ou supprimer une équipe engage toute l'usine, donc seul l'admin le peut
        # pour une création ou une suppression, exige le rôle admin
        if self.action in ('create', 'destroy'):
            return [IsAdmin()]
        # pour la lecture et la modification, exige d'être admin ou responsable de cette équipe
        return [IsStaffProduction(), IsAdminOrOwnerRespEquipe()]


# crée une vue qui s'appelle OperateurViewSet et qui gère les opérateurs
class OperateurViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : tous les opérateurs, avec leur équipe chargée d'avance
    queryset = Operateur.objects.select_related('equipe__responsable', 'user')
    # dit quel serializer elle utilise
    serializer_class = OperateurSerializer
    # dit que les permissions sont : être du personnel de l'usine, puis être admin ou responsable de l'équipe de l'opérateur
    permission_classes = [IsStaffProduction, IsAdminOrOwnerRespEquipe]
