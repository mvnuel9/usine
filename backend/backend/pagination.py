# importe PageNumberPagination, la pagination DRF par numéro de page
from rest_framework.pagination import PageNumberPagination


# crée une pagination qui s'appelle StandardPagination et qui hérite de PageNumberPagination
class StandardPagination(PageNumberPagination):
    # POURQUOI : sans pagination, une liste de milliers de lots ou d'achats serait envoyée d'un coup, ce qui ralentirait l'API et le navigateur
    # dit qu'une page contient 20 éléments par défaut
    page_size = 20
    # dit que le client peut demander une autre taille avec ?page_size=50
    page_size_query_param = 'page_size'
    # POURQUOI : sans plafond, un client pourrait demander ?page_size=1000000 et contourner la pagination
    # dit que la taille de page ne peut pas dépasser 100
    max_page_size = 100
