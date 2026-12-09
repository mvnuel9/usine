# importe include et path pour déclarer les routes
from django.urls import include, path
# importe le routeur qui génère automatiquement les routes d'un viewset
from rest_framework.routers import DefaultRouter

# importe nos vues
from .views import IncidentViewSet, LotViewSet, ProduitViewSet, TypeIncidentViewSet

# crée un routeur
router = DefaultRouter()
# dit au routeur de créer les routes /produits/
router.register('produits', ProduitViewSet, basename='produit')
# dit au routeur de créer les routes /lots/
router.register('lots', LotViewSet, basename='lot')
# dit au routeur de créer les routes /types-incident/
router.register('types-incident', TypeIncidentViewSet, basename='type-incident')
# dit au routeur de créer les routes /incidents/
router.register('incidents', IncidentViewSet, basename='incident')

# crée la liste des routes de l'application
urlpatterns = [
    # ajoute les routes générées par le routeur
    path('', include(router.urls)),
]
