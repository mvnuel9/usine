# importe include et path pour déclarer les routes
from django.urls import include, path
# importe le routeur qui génère automatiquement les routes d'un viewset
from rest_framework.routers import DefaultRouter

# importe nos vues
from .views import AtelierViewSet, LigneViewSet

# crée un routeur
router = DefaultRouter()
# dit au routeur de créer les routes /ateliers/ pour AtelierViewSet
router.register('ateliers', AtelierViewSet, basename='atelier')
# dit au routeur de créer les routes /lignes/ pour LigneViewSet
router.register('lignes', LigneViewSet, basename='ligne')

# crée la liste des routes de l'application
urlpatterns = [
    # ajoute les routes générées par le routeur
    path('', include(router.urls)),
]
