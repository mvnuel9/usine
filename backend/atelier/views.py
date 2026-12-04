# importe viewsets de DRF pour créer des vues qui font lister, créer, lire, modifier et supprimer
from rest_framework import viewsets

# importe le mixin qui transforme l'erreur de suppression protégée en message clair
from backend.mixins import ProtectedDeleteMixin
# importe les permissions de l'application users et de l'application atelier
from users.permissions import IsStaffProduction
from .models import Atelier, Ligne
from .permissions import IsAdminOrOwnerRespAtelier
from .serializers import AtelierSerializer, LigneSerializer


# crée une vue qui s'appelle AtelierViewSet et qui gère les ateliers
class AtelierViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : tous les ateliers, avec leur responsable chargé d'avance
    # POURQUOI : select_related récupère le responsable dans la même requête SQL, au lieu d'une requête par atelier
    queryset = Atelier.objects.select_related('responsable')
    # dit quel serializer elle utilise
    serializer_class = AtelierSerializer

    # POURQUOI : le diagramme « Gestion des ateliers » donne au responsable d'atelier les cas ajouter, modifier et supprimer un atelier ; la permission vérifie qu'il ne touche qu'au sien (l'admin garde tous les droits)
    # dit que les permissions sont : être du personnel de l'usine, puis être admin ou responsable de l'atelier concerné
    permission_classes = [IsStaffProduction, IsAdminOrOwnerRespAtelier]


# crée une vue qui s'appelle LigneViewSet et qui gère les lignes de fabrication
class LigneViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : toutes les lignes, avec leur atelier chargé d'avance
    queryset = Ligne.objects.select_related('atelier__responsable')
    # dit quel serializer elle utilise
    serializer_class = LigneSerializer
    # POURQUOI : le responsable d'atelier gère les lignes de son atelier (création, modification, suppression), l'admin gère toutes les lignes
    # dit que les permissions sont : être du personnel de l'usine, puis être admin ou responsable de l'atelier de la ligne
    permission_classes = [IsStaffProduction, IsAdminOrOwnerRespAtelier]
