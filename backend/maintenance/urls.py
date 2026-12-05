# importe include et path pour déclarer les routes
from django.urls import include, path
# importe le routeur qui génère automatiquement les routes d'un viewset
from rest_framework.routers import DefaultRouter

# importe nos vues
from .views import MachineViewSet, MaintenanceViewSet

# crée un routeur
router = DefaultRouter()
# dit au routeur de créer les routes /machines/
router.register('machines', MachineViewSet, basename='machine')
# dit au routeur de créer les routes /maintenances/
router.register('maintenances', MaintenanceViewSet, basename='maintenance')

# crée la liste des routes de l'application
urlpatterns = [
    # ajoute les routes générées par le routeur
    path('', include(router.urls)),
]
