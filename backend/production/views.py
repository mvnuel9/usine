# importe serializers (pour indiquer le type des filtres de l'URL) et viewsets (pour créer les vues)
from rest_framework import serializers, viewsets

# importe l'aide qui lit et valide un filtre de l'URL
from backend.filtres import lire_filtre
# importe le mixin qui transforme l'erreur de suppression protégée en message clair
from backend.mixins import ProtectedDeleteMixin
from .models import Incident, LotProduction, Produit, TypeIncident
from .permissions import CanEditOwnOrOwnAtelier, IsManagerOrReadOnly
from .serializers import (
    IncidentSerializer, LotSerializer, ProduitSerializer, TypeIncidentSerializer,
)


# crée une vue qui s'appelle ProduitViewSet et qui gère les produits
class ProduitViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : tous les produits
    queryset = Produit.objects.all()
    # dit quel serializer elle utilise
    serializer_class = ProduitSerializer
    # dit que tout le personnel lit, et que seuls l'admin et les responsables écrivent
    permission_classes = [IsManagerOrReadOnly]


# crée une vue qui s'appelle TypeIncidentViewSet et qui gère les types d'incident
class TypeIncidentViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : tous les types d'incident
    queryset = TypeIncident.objects.all()
    # dit quel serializer elle utilise
    serializer_class = TypeIncidentSerializer
    # dit que tout le personnel lit, et que seuls l'admin et les responsables écrivent
    permission_classes = [IsManagerOrReadOnly]


# crée une vue qui s'appelle LotViewSet et qui gère les lots de production
class LotViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quel serializer elle utilise
    serializer_class = LotSerializer
    # dit que tout le personnel lit, que les rôles de saisie écrivent, et que chacun ne modifie que ses lots (ou ceux de son atelier)
    permission_classes = [CanEditOwnOrOwnAtelier]

    # crée une méthode qui construit la liste des lots, avec les filtres de l'historique
    def get_queryset(self):
        # POURQUOI : select_related et prefetch_related chargent les relations d'avance, au lieu d'une requête SQL par lot
        # prépare la liste de tous les lots avec leurs relations
        qs = LotProduction.objects.select_related(
            'ligne__atelier__responsable', 'produit', 'cree_par').prefetch_related('ouvriers')
        # lit les filtres de l'URL, pour le cas « Consulter l'historique de production »
        debut = lire_filtre(self.request, 'date_debut', serializers.DateField())
        fin = lire_filtre(self.request, 'date_fin', serializers.DateField())
        ligne = lire_filtre(self.request, 'ligne', serializers.IntegerField())
        produit = lire_filtre(self.request, 'produit', serializers.IntegerField())
        # garde les lots à partir de la date de début, si elle est donnée
        if debut:
            qs = qs.filter(date_production__gte=debut)
        # garde les lots jusqu'à la date de fin, si elle est donnée
        if fin:
            qs = qs.filter(date_production__lte=fin)
        # garde les lots de la ligne donnée
        if ligne is not None:
            qs = qs.filter(ligne_id=ligne)
        # garde les lots du produit donné
        if produit is not None:
            qs = qs.filter(produit_id=produit)
        # renvoie la liste filtrée
        return qs

    # crée une méthode appelée à l'enregistrement d'un nouveau lot
    def perform_create(self, serializer):
        # enregistre le lot en y inscrivant l'utilisateur connecté comme auteur
        serializer.save(cree_par=self.request.user)


# crée une vue qui s'appelle IncidentViewSet et qui gère les incidents de production
class IncidentViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quel serializer elle utilise
    serializer_class = IncidentSerializer
    # dit que les règles sont les mêmes que pour les lots
    permission_classes = [CanEditOwnOrOwnAtelier]

    # crée une méthode qui construit la liste des incidents, avec un filtre par lot
    def get_queryset(self):
        # prépare la liste de tous les incidents avec leurs relations
        qs = Incident.objects.select_related(
            'lot__ligne__atelier__responsable', 'type_incident', 'declare_par')
        # lit le filtre de l'URL (par exemple ?lot=5)
        lot = lire_filtre(self.request, 'lot', serializers.IntegerField())
        # garde les incidents du lot donné
        if lot is not None:
            qs = qs.filter(lot_id=lot)
        # renvoie la liste filtrée
        return qs

    # crée une méthode appelée à l'enregistrement d'un nouvel incident
    def perform_create(self, serializer):
        # enregistre l'incident en y inscrivant l'utilisateur connecté comme auteur
        serializer.save(declare_par=self.request.user)
