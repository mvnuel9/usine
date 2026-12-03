# importe ProtectedError, l'erreur levée quand on supprime un objet encore utilisé ailleurs (on_delete=PROTECT)
from django.db.models import ProtectedError
# importe status pour les codes HTTP et Response pour renvoyer une réponse
from rest_framework import status
from rest_framework.response import Response


# crée un mixin qui s'appelle ProtectedDeleteMixin (un bloc de comportement à ajouter à une vue)
class ProtectedDeleteMixin:
    # crée une méthode qui remplace la suppression normale de la vue
    def destroy(self, request, *args, **kwargs):
        # essaie de supprimer l'objet de la façon habituelle
        try:
            return super().destroy(request, *args, **kwargs)
        # POURQUOI : sans ce try, la base refuse la suppression et l'utilisateur reçoit une erreur 500 incompréhensible ; 409 (conflit) dit clairement que l'objet est encore utilisé
        # si l'objet est encore utilisé ailleurs, renvoie une erreur 409 avec un message clair
        except ProtectedError:
            return Response(
                {'detail': "Suppression impossible : cet élément est encore utilisé ailleurs."},
                status=status.HTTP_409_CONFLICT,
            )
