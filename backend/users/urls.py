# importe include et path pour déclarer les routes
from django.urls import include, path
# importe le routeur qui génère automatiquement les routes d'un viewset
from rest_framework.routers import DefaultRouter
# importe les vues JWT : une pour se connecter, une pour renouveler le token d'accès
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# importe nos vues
from .views import MeView, PasswordChangeView, UserViewSet

# crée un routeur
router = DefaultRouter()
# dit au routeur de créer les routes /users/ pour UserViewSet
router.register('users', UserViewSet, basename='user')

# crée la liste des routes de l'application
urlpatterns = [
    # POURQUOI : on réutilise les vues JWT de simplejwt au lieu de fabriquer nous-mêmes les tokens, car la sécurité des tokens est délicate à écrire soi-même
    # crée la route auth/login/ qui vérifie email + mot de passe et renvoie les tokens access et refresh
    path('auth/login/', TokenObtainPairView.as_view(), name='login'),
    # crée la route auth/refresh/ qui échange un refresh token contre un nouvel access token
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # crée la route auth/me/ qui affiche ou modifie le profil connecté
    path('auth/me/', MeView.as_view(), name='me'),
    # crée la route auth/password/ qui change le mot de passe
    path('auth/password/', PasswordChangeView.as_view(), name='password_change'),
    # ajoute les routes générées par le routeur (/users/)
    path('', include(router.urls)),
]
