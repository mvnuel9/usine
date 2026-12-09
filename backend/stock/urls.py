# importe include et path pour déclarer les routes
from django.urls import include, path
# importe le routeur qui génère automatiquement les routes d'un viewset
from rest_framework.routers import DefaultRouter

# importe nos vues
from .views import AchatViewSet, FournisseurViewSet, NomenclatureViewSet, PieceViewSet

# crée un routeur
router = DefaultRouter()
# dit au routeur de créer les routes /fournisseurs/
router.register('fournisseurs', FournisseurViewSet, basename='fournisseur')
# dit au routeur de créer les routes /pieces/
router.register('pieces', PieceViewSet, basename='piece')
# dit au routeur de créer les routes /achats/
router.register('achats', AchatViewSet, basename='achat')
# dit au routeur de créer les routes /nomenclature/
router.register('nomenclature', NomenclatureViewSet, basename='nomenclature')

# crée la liste des routes de l'application
urlpatterns = [
    # ajoute les routes générées par le routeur
    path('', include(router.urls)),
]
