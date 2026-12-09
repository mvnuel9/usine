# importe serializers (pour indiquer le type des filtres de l'URL), viewsets (pour créer les vues) et mixins (pour limiter les actions possibles)
from rest_framework import mixins, serializers, viewsets

# importe l'aide qui lit et valide un filtre de l'URL, et le mixin qui transforme l'erreur de suppression protégée en message clair
from backend.filtres import lire_filtre
from backend.mixins import ProtectedDeleteMixin
from .models import Achat, Fournisseur, Nomenclature, Piece
from .permissions import IsGestionnaireOrReadOnly
from .serializers import AchatSerializer, FournisseurSerializer, NomenclatureSerializer, PieceSerializer


# crée une vue qui s'appelle FournisseurViewSet et qui gère les fournisseurs (dont le cas « Afficher un fournisseur »)
class FournisseurViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quels objets elle gère : tous les fournisseurs
    queryset = Fournisseur.objects.all()
    # dit quel serializer elle utilise
    serializer_class = FournisseurSerializer
    # dit que tout le personnel lit, et que seuls l'admin et le gestionnaire des stocks écrivent
    permission_classes = [IsGestionnaireOrReadOnly]


# crée une vue qui s'appelle PieceViewSet et qui gère les pièces (dont les cas « Consulter le stock » et « Signaler les pièces en rupture »)
class PieceViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quel serializer elle utilise
    serializer_class = PieceSerializer
    # dit que tout le personnel lit, et que seuls l'admin et le gestionnaire des stocks écrivent
    permission_classes = [IsGestionnaireOrReadOnly]

    # crée une méthode qui construit la liste des pièces, avec le filtre de rupture
    def get_queryset(self):
        # prépare la liste de toutes les pièces
        qs = Piece.objects.all()
        # lit le filtre de l'URL (par exemple ?rupture=true)
        rupture = lire_filtre(self.request, 'rupture', serializers.BooleanField())
        # si on demande les pièces en rupture, garde celles dont le stock est à 0
        if rupture is True:
            qs = qs.filter(quantite_stock=0)
        # si on demande les pièces qui ne sont pas en rupture, garde les autres
        elif rupture is False:
            qs = qs.filter(quantite_stock__gt=0)
        # renvoie la liste filtrée
        return qs


# crée une vue qui s'appelle AchatViewSet et qui enregistre et consulte les achats
# POURQUOI : on ne garde que créer, lister et lire (pas de modification ni de suppression) ; l'achat a déjà augmenté le stock, le modifier après coup décalerait le stock de l'historique ; pour une erreur de saisie, on passe par l'administration
class AchatViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    # dit quel serializer elle utilise
    serializer_class = AchatSerializer
    # dit que tout le personnel lit, et que seuls l'admin et le gestionnaire des stocks écrivent
    permission_classes = [IsGestionnaireOrReadOnly]

    # crée une méthode qui construit la liste des achats, avec les filtres de l'historique
    def get_queryset(self):
        # prépare la liste de tous les achats avec leurs relations
        qs = Achat.objects.select_related('piece', 'fournisseur', 'enregistre_par')
        # lit les filtres de l'URL, pour le cas « Consulter l'historique des achats »
        piece = lire_filtre(self.request, 'piece', serializers.IntegerField())
        fournisseur = lire_filtre(self.request, 'fournisseur', serializers.IntegerField())
        debut = lire_filtre(self.request, 'date_debut', serializers.DateField())
        fin = lire_filtre(self.request, 'date_fin', serializers.DateField())
        # garde les achats de la pièce donnée
        if piece is not None:
            qs = qs.filter(piece_id=piece)
        # garde les achats du fournisseur donné
        if fournisseur is not None:
            qs = qs.filter(fournisseur_id=fournisseur)
        # garde les achats à partir de la date de début
        if debut:
            qs = qs.filter(date_achat__gte=debut)
        # garde les achats jusqu'à la date de fin
        if fin:
            qs = qs.filter(date_achat__lte=fin)
        # renvoie la liste filtrée
        return qs

    # crée une méthode appelée à l'enregistrement d'un nouvel achat
    def perform_create(self, serializer):
        # enregistre l'achat en y inscrivant l'utilisateur connecté comme auteur
        serializer.save(enregistre_par=self.request.user)


# crée une vue qui s'appelle NomenclatureViewSet et qui gère la composition des pièces
class NomenclatureViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quel serializer elle utilise
    serializer_class = NomenclatureSerializer
    # dit que tout le personnel lit (l'opérateur consulte la nomenclature), et que seuls l'admin et le gestionnaire des stocks écrivent
    permission_classes = [IsGestionnaireOrReadOnly]

    # crée une méthode qui construit la liste des compositions, avec un filtre par pièce composée
    def get_queryset(self):
        # prépare la liste de toutes les compositions avec leurs pièces
        qs = Nomenclature.objects.select_related('piece_composee', 'piece_composant')
        # lit le filtre de l'URL (par exemple ?piece=3 pour voir ce que contient la pièce 3)
        piece = lire_filtre(self.request, 'piece', serializers.IntegerField())
        # garde les compositions de la pièce donnée
        if piece is not None:
            qs = qs.filter(piece_composee_id=piece)
        # renvoie la liste filtrée
        return qs
