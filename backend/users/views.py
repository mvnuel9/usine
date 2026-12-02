# importe les outils DRF : vues génériques, permissions de base, codes HTTP et viewsets
from rest_framework import generics, permissions, status, viewsets
# importe Response pour renvoyer une réponse HTTP
from rest_framework.response import Response

# importe la table User
from .models import User
# importe la permission réservée aux admins
from .permissions import IsAdmin
# importe les serializers dont les vues ont besoin
from .serializers import (
    PasswordChangeSerializer, ProfileUpdateSerializer,
    UserCreateSerializer, UserSerializer, UserUpdateSerializer,
)


# crée une vue qui s'appelle MeView et qui permet de lire et modifier le profil de l'utilisateur connecté
class MeView(generics.RetrieveUpdateAPIView):
    # dit que seuls les utilisateurs connectés y ont accès
    permission_classes = [permissions.IsAuthenticated]

    # crée une méthode qui dit quel objet afficher
    def get_object(self):
        # renvoie toujours l'utilisateur connecté, jamais un autre
        # POURQUOI : on ne lit aucun id dans l'URL, donc il est impossible de consulter ou modifier le profil de quelqu'un d'autre
        return self.request.user

    # crée une méthode qui choisit le serializer selon la requête
    def get_serializer_class(self):
        # en lecture (GET), utilise le serializer qui affiche le rôle
        if self.request.method == 'GET':
            return UserSerializer
        # en écriture, utilise celui qui interdit de changer le rôle
        return ProfileUpdateSerializer


# crée une vue qui s'appelle PasswordChangeView et qui permet de changer son mot de passe
class PasswordChangeView(generics.GenericAPIView):
    # dit quel serializer valide les données
    serializer_class = PasswordChangeSerializer
    # dit que seuls les utilisateurs connectés y ont accès
    permission_classes = [permissions.IsAuthenticated]

    # crée une méthode qui répond aux requêtes POST
    def post(self, request):
        # prépare le serializer avec les données reçues
        s = self.get_serializer(data=request.data)
        # vérifie les données et renvoie une erreur 400 si elles sont invalides
        s.is_valid(raise_exception=True)
        # enregistre le nouveau mot de passe
        s.save()
        # répond "succès, rien à renvoyer"
        return Response(status=status.HTTP_204_NO_CONTENT)


# crée une vue qui s'appelle UserViewSet et qui fait lister, créer, lire, modifier et supprimer les comptes
class UserViewSet(viewsets.ModelViewSet):
    # dit quels objets elle gère : tous les utilisateurs, triés par email
    queryset = User.objects.all().order_by('email')
    # dit que seuls les admins y ont accès (c'est le seul moyen de créer un compte)
    # POURQUOI : il n'y a pas d'inscription publique ; dans une usine, les comptes sont ceux du personnel réel et c'est l'admin qui les crée
    permission_classes = [IsAdmin]

    # crée une méthode qui choisit le serializer selon l'action demandée
    def get_serializer_class(self):
        # pour une création, utilise le serializer qui accepte le mot de passe et le rôle
        if self.action == 'create':
            return UserCreateSerializer
        # pour une modification, utilise celui qui accepte le rôle mais pas le mot de passe
        if self.action in ('update', 'partial_update'):
            return UserUpdateSerializer
        # pour le reste (liste, détail), utilise celui de lecture
        return UserSerializer

    # crée une méthode appelée quand on supprime un compte
    def perform_destroy(self, instance):
        # désactive le compte au lieu de l'effacer, pour garder l'historique
        # POURQUOI : plus tard, des lots, incidents et maintenances seront liés à cet utilisateur ; les effacer ferait perdre ces données ou casserait la base
        instance.is_active = False
        # enregistre uniquement ce changement dans la base de données
        instance.save(update_fields=['is_active'])
