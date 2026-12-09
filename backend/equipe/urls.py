# importe include et path pour déclarer les routes
from django.urls import include, path
# importe le routeur qui génère automatiquement les routes d'un viewset
from rest_framework.routers import DefaultRouter

# importe nos vues
from .views import EquipeViewSet, OperateurViewSet

# crée un routeur
router = DefaultRouter()
# dit au routeur de créer les routes /equipes/ pour EquipeViewSet
router.register('equipes', EquipeViewSet, basename='equipe')
# dit au routeur de créer les routes /operateurs/ pour OperateurViewSet
router.register('operateurs', OperateurViewSet, basename='operateur')

# crée la liste des routes de l'application
urlpatterns = [
    # ajoute les routes générées par le routeur
    path('', include(router.urls)),
]
