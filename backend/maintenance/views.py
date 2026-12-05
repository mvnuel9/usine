# importe serializers (pour indiquer le type des filtres de l'URL), viewsets (pour créer les vues) et mixins (pour limiter les actions possibles)
from rest_framework import mixins, serializers, viewsets

# importe l'aide qui lit et valide un filtre de l'URL, et le mixin qui transforme l'erreur de suppression protégée en message clair
from backend.filtres import lire_filtre
from backend.mixins import ProtectedDeleteMixin
from .models import ETATS_MACHINE, Machine, Maintenance
from .permissions import MachinePermission, MaintenancePermission
from .serializers import MachineSerializer, MaintenanceSerializer


# crée une vue qui s'appelle MachineViewSet et qui gère les machines
class MachineViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    # dit quel serializer elle utilise
    serializer_class = MachineSerializer
    # dit que tout le personnel lit, et que l'admin et les responsables d'atelier écrivent (chacun sur son atelier)
    permission_classes = [MachinePermission]

    # crée une méthode qui construit la liste des machines, avec des filtres
    def get_queryset(self):
        # prépare la liste de toutes les machines avec leur ligne
        qs = Machine.objects.select_related('ligne__atelier__responsable')
        # lit les filtres de l'URL
        ligne = lire_filtre(self.request, 'ligne', serializers.IntegerField())
        etat = lire_filtre(self.request, 'etat', serializers.ChoiceField(choices=ETATS_MACHINE))
        # garde les machines de la ligne donnée
        if ligne is not None:
            qs = qs.filter(ligne_id=ligne)
        # POURQUOI : ?etat=a_retirer liste d'un coup les machines à remplacer pour cause de vieillesse
        # garde les machines dans l'état donné
        if etat:
            qs = qs.filter(etat=etat)
        # renvoie la liste filtrée
        return qs


# crée une vue qui s'appelle MaintenanceViewSet et qui enregistre et consulte les maintenances
# POURQUOI : on ne garde pas la suppression, car la maintenance a déjà retiré des pièces du stock et sert d'historique ; une erreur de saisie se corrige par modification, ou par l'administration
class MaintenanceViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin, viewsets.GenericViewSet,
):
    # dit quel serializer elle utilise
    serializer_class = MaintenanceSerializer
    # dit que tout le personnel lit, que les rôles de saisie écrivent, et que chacun ne modifie que ses maintenances (ou celles de son atelier)
    permission_classes = [MaintenancePermission]

    # crée une méthode qui construit la liste des maintenances, avec des filtres
    def get_queryset(self):
        # prépare la liste de toutes les maintenances avec leurs relations
        qs = Maintenance.objects.select_related(
            'machine__ligne__atelier__responsable', 'cree_par'
        ).prefetch_related('operateurs', 'pieces_consommees')
        # lit les filtres de l'URL
        machine = lire_filtre(self.request, 'machine', serializers.IntegerField())
        ligne = lire_filtre(self.request, 'ligne', serializers.IntegerField())
        debut = lire_filtre(self.request, 'date_debut', serializers.DateField())
        fin = lire_filtre(self.request, 'date_fin', serializers.DateField())
        # garde les maintenances de la machine donnée
        if machine is not None:
            qs = qs.filter(machine_id=machine)
        # garde les maintenances des machines de la ligne donnée
        if ligne is not None:
            qs = qs.filter(machine__ligne_id=ligne)
        # garde les maintenances à partir du jour de début
        if debut:
            qs = qs.filter(debut__date__gte=debut)
        # garde les maintenances jusqu'au jour de fin
        if fin:
            qs = qs.filter(debut__date__lte=fin)
        # renvoie la liste filtrée
        return qs

    # crée une méthode appelée à l'enregistrement d'une nouvelle maintenance
    def perform_create(self, serializer):
        # enregistre la maintenance en y inscrivant l'utilisateur connecté comme auteur
        serializer.save(cree_par=self.request.user)
