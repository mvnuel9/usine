# importe serializers pour valider les valeurs avec les champs DRF
from rest_framework import serializers


# crée une aide qui lit un paramètre de l'URL et le valide avec le champ DRF donné
def lire_filtre(request, nom, champ):
    # lit la valeur du paramètre dans l'URL (par exemple ?ligne=3)
    valeur = request.query_params.get(nom)
    # si le paramètre est absent, renvoie rien
    if valeur is None:
        return None
    # POURQUOI : sans cette validation, une date ou un nombre mal écrit dans l'URL provoquerait une erreur 500 ; ici l'utilisateur reçoit une erreur 400 claire
    # vérifie la valeur et la convertit, ou renvoie une erreur 400
    try:
        return champ.run_validation(valeur)
    except serializers.ValidationError as e:
        raise serializers.ValidationError({nom: e.detail})
