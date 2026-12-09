# importe APITestCase, la classe de base pour tester une API
from rest_framework.test import APITestCase

# importe les tables utilisées par les tests
from atelier.models import Atelier, Ligne
from equipe.models import Equipe, Operateur
from users.models import User
from .models import Incident, LotProduction, Produit, TypeIncident

# crée un mot de passe valide réutilisé dans tous les tests
PWD = 'Str0ng-pass-123'


# crée un groupe de tests de la production
class ProductionTests(APITestCase):
    # prépare, avant chaque test, les comptes, deux ateliers avec une ligne chacun, un produit, un type d'incident et deux ouvriers
    def setUp(self):
        mk = lambda email, role: User.objects.create_user(email, email.split('@')[0], PWD, role=role)
        self.admin = mk('a@x.com', User.ADMIN)
        self.ra1 = mk('ra1@x.com', User.RESP_ATELIER)
        self.ra2 = mk('ra2@x.com', User.RESP_ATELIER)
        self.re = mk('re@x.com', User.RESP_EQUIPE)
        self.op1 = mk('op1@x.com', User.OPERATEUR)
        self.op2 = mk('op2@x.com', User.OPERATEUR)
        self.gest = mk('g@x.com', User.GESTIONNAIRE)
        self.l1 = Ligne.objects.create(
            numero=1, nb_operateurs=3, atelier=Atelier.objects.create(numero=1, libelle='A1', responsable=self.ra1))
        self.l2 = Ligne.objects.create(
            numero=2, nb_operateurs=3, atelier=Atelier.objects.create(numero=2, libelle='A2', responsable=self.ra2))
        equipe = Equipe.objects.create(numero=1, libelle='Matin', responsable=self.re)
        self.o1 = Operateur.objects.create(matricule='M1', nom='A', prenom='B', date_entree='2024-01-01', equipe=equipe)
        self.o2 = Operateur.objects.create(matricule='M2', nom='C', prenom='D', date_entree='2024-01-01', equipe=equipe)
        self.thon = Produit.objects.create(reference='P1', designation='Boîte de thon', prix_vente=500)
        self.panne = TypeIncident.objects.create(code='PAN', libelle='Panne')

    # crée une aide qui connecte le client de test avec l'email donné et enregistre son token
    def login(self, email):
        r = self.client.post('/api/auth/login/', {'email': email, 'password': PWD})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    # crée une aide qui renvoie les données d'un lot sur la ligne donnée
    def lot_data(self, numero='L1', ligne=None, ouvriers=None, date='2026-12-01'):
        return {'numero': numero, 'date_production': date, 'ligne': (ligne or self.l1).id,
                'produit': self.thon.id, 'ouvriers': ouvriers if ouvriers is not None else [self.o1.id]}

    # crée une aide qui enregistre un lot en tant que l'utilisateur donné et renvoie son id
    def make_lot(self, email, **kw):
        self.login(email)
        r = self.client.post('/api/lots/', self.lot_data(**kw))
        self.assertEqual(r.status_code, 201, r.data)
        return r.data['id']

    # vérifie qu'il faut être connecté, et que tout le personnel, gestionnaire compris, peut lire
    def test_read_rules(self):
        self.assertEqual(self.client.get('/api/lots/').status_code, 401)
        self.login('g@x.com')
        for url in ('produits', 'lots', 'types-incident', 'incidents'):
            self.assertEqual(self.client.get(f'/api/{url}/').status_code, 200)

    # vérifie que le gestionnaire des stocks ne peut rien saisir en production
    def test_gestionnaire_cannot_write(self):
        self.login('g@x.com')
        self.assertEqual(self.client.post('/api/lots/', self.lot_data()).status_code, 403)
        self.assertEqual(self.client.post('/api/produits/', {
            'reference': 'P2', 'designation': 'X', 'prix_vente': 100}).status_code, 403)

    # vérifie que l'admin et les responsables gèrent les produits, mais pas les opérateurs, et qu'un prix négatif est refusé
    def test_produits_rules(self):
        data = {'reference': 'P2', 'designation': 'Sardines', 'prix_vente': 750, 'quantite_stock': 10}
        self.login('op1@x.com')
        self.assertEqual(self.client.post('/api/produits/', data).status_code, 403)
        self.login('re@x.com')
        self.assertEqual(self.client.post('/api/produits/', data).status_code, 201)
        self.assertEqual(self.client.post('/api/produits/', dict(data, reference='P3', prix_vente=-5)).status_code, 400)

    # vérifie que le prix est un entier en FCFA (pas de décimales)
    def test_prix_is_integer(self):
        self.login('a@x.com')
        r = self.client.get(f'/api/produits/{self.thon.id}/')
        self.assertEqual(r.data['prix_vente'], 500)
        r = self.client.patch(f'/api/produits/{self.thon.id}/', {'prix_vente': 12.5})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'un opérateur enregistre un lot, et que l'auteur est bien lui
    def test_operateur_creates_lot(self):
        lot_id = self.make_lot('op1@x.com')
        self.assertEqual(LotProduction.objects.get(pk=lot_id).cree_par, self.op1)

    # vérifie qu'on ne peut pas se faire passer pour un autre auteur
    def test_cree_par_cannot_be_forged(self):
        self.login('op1@x.com')
        r = self.client.post('/api/lots/', dict(self.lot_data(), cree_par=self.op2.id))
        self.assertEqual(r.status_code, 201)
        self.assertEqual(LotProduction.objects.get(pk=r.data['id']).cree_par, self.op1)

    # vérifie qu'un lot sans ouvrier est refusé
    def test_lot_needs_ouvriers(self):
        self.login('op1@x.com')
        self.assertEqual(self.client.post('/api/lots/', self.lot_data(ouvriers=[])).status_code, 400)

    # vérifie qui peut modifier un lot : l'auteur, le responsable de l'atelier de la ligne et l'admin, mais pas les autres
    def test_lot_edit_rules(self):
        lot_id = self.make_lot('op1@x.com')
        url = f'/api/lots/{lot_id}/'
        for email, code in (('op2@x.com', 403), ('ra2@x.com', 403), ('re@x.com', 403),
                            ('op1@x.com', 200), ('ra1@x.com', 200), ('a@x.com', 200)):
            self.login(email)
            self.assertEqual(self.client.patch(url, {'date_production': '2026-12-02'}).status_code, code, email)

    # vérifie le filtre de l'historique par date, par ligne et par produit, et le refus d'une date invalide
    def test_history_filters(self):
        self.make_lot('op1@x.com', numero='L1', date='2026-11-01')
        self.make_lot('op1@x.com', numero='L2', date='2026-12-01', ligne=self.l2)
        nums = lambda q: sorted(x['numero'] for x in self.client.get('/api/lots/' + q).data['results'])
        self.assertEqual(nums(''), ['L1', 'L2'])
        self.assertEqual(nums('?date_debut=2026-11-15'), ['L2'])
        self.assertEqual(nums('?date_fin=2026-11-15'), ['L1'])
        self.assertEqual(nums(f'?ligne={self.l1.id}'), ['L1'])
        self.assertEqual(nums(f'?produit={self.thon.id}'), ['L1', 'L2'])
        self.assertEqual(self.client.get('/api/lots/?date_debut=pas-une-date').status_code, 400)
        self.assertEqual(self.client.get('/api/lots/?ligne=abc').status_code, 400)

    # vérifie qu'un opérateur déclare un incident (auteur enregistré) et qu'un seul incident par numéro est accepté
    def test_operateur_declares_incident(self):
        lot_id = self.make_lot('op1@x.com')
        data = {'numero': 1, 'lot': lot_id, 'type_incident': self.panne.id, 'temps_arret': 45}
        r = self.client.post('/api/incidents/', data)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Incident.objects.get(pk=r.data['id']).declare_par, self.op1)
        self.assertEqual(self.client.post('/api/incidents/', data).status_code, 400)

    # vérifie qui peut corriger un incident : l'auteur, le responsable de l'atelier de la ligne et l'admin
    def test_incident_edit_rules(self):
        lot_id = self.make_lot('op1@x.com')
        r = self.client.post('/api/incidents/', {
            'numero': 1, 'lot': lot_id, 'type_incident': self.panne.id, 'temps_arret': 45})
        url = f'/api/incidents/{r.data["id"]}/'
        for email, code in (('op2@x.com', 403), ('ra2@x.com', 403),
                            ('op1@x.com', 200), ('ra1@x.com', 200), ('a@x.com', 200)):
            self.login(email)
            self.assertEqual(self.client.patch(url, {'temps_arret': 60}).status_code, code, email)

    # vérifie que les opérateurs ne gèrent pas les types d'incident, mais que les responsables oui
    def test_type_incident_rules(self):
        data = {'code': 'ARR', 'libelle': 'Arrêt'}
        self.login('op1@x.com')
        self.assertEqual(self.client.post('/api/types-incident/', data).status_code, 403)
        self.login('ra1@x.com')
        self.assertEqual(self.client.post('/api/types-incident/', data).status_code, 201)

    # vérifie qu'on ne supprime ni un produit, ni un lot, ni un type d'incident encore utilisés (réponse 409)
    def test_protected_deletes(self):
        lot_id = self.make_lot('op1@x.com')
        self.client.post('/api/incidents/', {
            'numero': 1, 'lot': lot_id, 'type_incident': self.panne.id, 'temps_arret': 10})
        self.login('a@x.com')
        self.assertEqual(self.client.delete(f'/api/produits/{self.thon.id}/').status_code, 409)
        self.assertEqual(self.client.delete(f'/api/lots/{lot_id}/').status_code, 409)
        self.assertEqual(self.client.delete(f'/api/types-incident/{self.panne.id}/').status_code, 409)
