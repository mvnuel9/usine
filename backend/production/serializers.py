# importe serializers de DRF pour transformer les objets en JSON et valider les données reçues
from rest_framework import serializers

# importe les tables de l'application
from .models import Incident, LotProduction, Produit, TypeIncident


# crée un serializer qui s'appelle ProduitSerializer et qui hérite de ModelSerializer
class ProduitSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Produit
        model = Produit
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'reference', 'designation', 'prix_vente', 'quantite_stock']


# crée un serializer qui s'appelle TypeIncidentSerializer et qui hérite de ModelSerializer
class TypeIncidentSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table TypeIncident
        model = TypeIncident
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'code', 'libelle']


# crée un serializer qui s'appelle LotSerializer et qui hérite de ModelSerializer
class LotSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table LotProduction
        model = LotProduction
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'numero', 'date_production', 'ligne', 'produit', 'ouvriers', 'cree_par']
        # POURQUOI : cree_par est rempli par la vue avec l'utilisateur connecté ; s'il était modifiable, on pourrait se faire passer pour quelqu'un d'autre
        # dit que cree_par est en lecture seule
        read_only_fields = ['cree_par']

    # crée une méthode qui vérifie le champ ouvriers
    def validate_ouvriers(self, value):
        # POURQUOI : l'énoncé dit qu'un lot comprend « le ou les ouvriers » qui ont œuvré dessus, donc au moins un
        # si la liste des ouvriers est vide, renvoie une erreur
        if not value:
            raise serializers.ValidationError("Un lot doit avoir au moins un ouvrier.")
        # sinon renvoie la valeur telle quelle
        return value


# crée un serializer qui s'appelle IncidentSerializer et qui hérite de ModelSerializer
class IncidentSerializer(serializers.ModelSerializer):
    # configure le serializer
    class Meta:
        # dit qu'il travaille sur la table Incident
        model = Incident
        # dit quels champs sont affichés et acceptés
        fields = ['id', 'numero', 'lot', 'type_incident', 'temps_arret', 'declare_par']
        # dit que declare_par est en lecture seule (rempli par la vue)
        read_only_fields = ['declare_par']
