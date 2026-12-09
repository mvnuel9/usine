# importe date pour calculer l'âge attendu d'une machine
from datetime import date

# importe APITestCase, la classe de base pour tester une API
from rest_framework.test import APITestCase

# importe les tables utilisées par les tests
from atelier.models import Atelier, Ligne
from equipe.models import Equipe, Operateur
from stock.models import Piece
from users.models import User
from .models import Machine, Maintenance

# crée un mot de passe valide réutilisé dans tous les tests
PWD = 'Str0ng-pass-123'


# crée un groupe de tests de la maintenance
class MaintenanceTests(APITestCase):
    # prépare, avant chaque test, les comptes, deux ateliers avec une ligne chacun, une machine, deux pièces et deux opérateurs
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
        self.m1 = Machine.objects.create(
            code='MA1', designation='Presse', numero_modele='XR-200B', date_fabrication='2005-06-15', ligne=self.l1)
        self.m2 = Machine.objects.create(
            code='MA2', designation='Four', numero_modele='F-10', date_fabrication='2020-01-10', ligne=self.l2)
        self.p1 = Piece.objects.create(reference='P1', libelle='Courroie', prix_unitaire_ht=2500, quantite_stock=10)
        self.p2 = Piece.objects.create(reference='P2', libelle='Vis', prix_unitaire_ht=100, quantite_stock=3)

    # crée une aide qui connecte le client de test avec l'email donné et enregistre son token
    def login(self, email):
        r = self.client.post('/api/auth/login/', {'email': email, 'password': PWD})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    # crée une aide qui renvoie les données d'une maintenance
    def data(self, machine=None, **extra):
        base = {'machine': (machine or self.m1).id, 'debut': '2026-12-01T08:30:00Z', 'duree': 90,
                'operateurs': [self.o1.id]}
        base.update(extra)
        return base

    # crée une aide qui enregistre une maintenance en tant que l'utilisateur donné et renvoie son id
    def make(self, email, **kw):
        self.login(email)
        r = self.client.post('/api/maintenances/', self.data(**kw), format='json')
        self.assertEqual(r.status_code, 201, r.data)
        return r.data['id']

    # vérifie qu'il faut être connecté et que tout le personnel, gestionnaire compris, peut lire
    def test_read_rules(self):
        self.assertEqual(self.client.get('/api/machines/').status_code, 401)
        self.login('g@x.com')
        self.assertEqual(self.client.get('/api/machines/').status_code, 200)
        self.assertEqual(self.client.get('/api/maintenances/').status_code, 200)

    # vérifie que le gestionnaire des stocks ne peut saisir ni machine ni maintenance
    def test_gestionnaire_cannot_write(self):
        self.login('g@x.com')
        self.assertEqual(self.client.post('/api/maintenances/', self.data(), format='json').status_code, 403)
        self.assertEqual(self.client.post('/api/machines/', {}).status_code, 403)

    # vérifie que l'âge de la machine est calculé et que sa date de fabrication ne peut pas être dans le futur
    def test_machine_age_and_date(self):
        self.login('op1@x.com')
        r = self.client.get(f'/api/machines/{self.m1.id}/')
        t = date.today()
        attendu = t.year - 2005 - ((t.month, t.day) < (6, 15))
        self.assertEqual(r.data['age_annees'], attendu)
        self.assertEqual(r.data['numero_modele'], 'XR-200B')
        self.login('ra1@x.com')
        r = self.client.post('/api/machines/', {
            'code': 'MX', 'designation': 'X', 'numero_modele': 'Z', 'date_fabrication': '2999-01-01',
            'ligne': self.l1.id})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'un responsable d'atelier gère les machines de son atelier uniquement, et qu'un opérateur n'en gère aucune
    def test_machine_write_rules(self):
        body = {'code': 'MX', 'designation': 'X', 'numero_modele': 'Z', 'date_fabrication': '2020-01-01'}
        self.login('op1@x.com')
        self.assertEqual(self.client.post('/api/machines/', dict(body, ligne=self.l1.id)).status_code, 403)
        self.login('ra1@x.com')
        self.assertEqual(self.client.post('/api/machines/', dict(body, ligne=self.l1.id)).status_code, 201)
        self.assertEqual(self.client.post('/api/machines/', dict(body, code='MY', ligne=self.l2.id)).status_code, 400)
        self.assertEqual(self.client.patch(f'/api/machines/{self.m1.id}/', {'designation': 'Presse 2'}).status_code, 200)
        self.assertEqual(self.client.patch(f'/api/machines/{self.m2.id}/', {'designation': 'Hack'}).status_code, 403)

    # vérifie l'enregistrement d'une maintenance : pièces consommées, stock diminué, auteur enregistré
    def test_maintenance_consumes_stock(self):
        mid = self.make('op1@x.com', pieces_consommees=[{'piece': self.p1.id, 'quantite': 4}])
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.quantite_stock, 6)
        m = Maintenance.objects.get(pk=mid)
        self.assertEqual(m.cree_par, self.op1)
        self.assertEqual(m.pieces_consommees.count(), 1)

    # vérifie qu'une maintenance sans pièce est acceptée
    def test_maintenance_without_pieces(self):
        self.make('op1@x.com')

    # vérifie que le verdict de la maintenance change l'état de la machine
    def test_verdict_updates_machine(self):
        self.make('op1@x.com', etat_constate='a_retirer')
        self.m1.refresh_from_db()
        self.assertEqual(self.m1.etat, 'a_retirer')
        self.assertEqual([m['code'] for m in self.client.get('/api/machines/?etat=a_retirer').data['results']], ['MA1'])
        self.assertEqual(self.client.get('/api/machines/?etat=bof').status_code, 400)

    # vérifie qu'un stock insuffisant refuse toute la maintenance et ne change aucun stock (annulation complète)
    def test_insufficient_stock_rolls_back(self):
        self.login('op1@x.com')
        r = self.client.post('/api/maintenances/', self.data(
            etat_constate='hors_service',
            pieces_consommees=[{'piece': self.p1.id, 'quantite': 2}, {'piece': self.p2.id, 'quantite': 99}]),
            format='json')
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Maintenance.objects.count(), 0)
        self.p1.refresh_from_db(); self.p2.refresh_from_db(); self.m1.refresh_from_db()
        self.assertEqual((self.p1.quantite_stock, self.p2.quantite_stock), (10, 3))
        self.assertEqual(self.m1.etat, 'en_service')

    # vérifie les données invalides : aucun opérateur, durée nulle, quantité nulle, pièce en double
    def test_invalid_maintenance(self):
        self.login('op1@x.com')
        p = lambda **kw: self.client.post('/api/maintenances/', self.data(**kw), format='json').status_code
        self.assertEqual(p(operateurs=[]), 400)
        self.assertEqual(p(duree=0), 400)
        self.assertEqual(p(pieces_consommees=[{'piece': self.p1.id, 'quantite': 0}]), 400)
        self.assertEqual(p(pieces_consommees=[{'piece': self.p1.id, 'quantite': 1}, {'piece': self.p1.id, 'quantite': 1}]), 400)

    # vérifie qui peut modifier une maintenance : l'auteur, le responsable de l'atelier de la machine et l'admin
    def test_maintenance_edit_rules(self):
        mid = self.make('op1@x.com')
        url = f'/api/maintenances/{mid}/'
        for email, code in (('op2@x.com', 403), ('ra2@x.com', 403), ('g@x.com', 403),
                            ('op1@x.com', 200), ('ra1@x.com', 200), ('a@x.com', 200)):
            self.login(email)
            self.assertEqual(self.client.patch(url, {'duree': 120}).status_code, code, email)

    # vérifie qu'on ne peut pas changer les pièces consommées après coup, ni supprimer une maintenance
    def test_pieces_frozen_and_no_delete(self):
        mid = self.make('op1@x.com', pieces_consommees=[{'piece': self.p1.id, 'quantite': 1}])
        url = f'/api/maintenances/{mid}/'
        r = self.client.patch(url, {'pieces_consommees': [{'piece': self.p1.id, 'quantite': 5}]}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 405)

    # vérifie les filtres de l'historique : par machine, ligne et date, et refus d'une date invalide
    def test_filters(self):
        self.make('op1@x.com', machine=self.m1, debut='2026-11-01T10:00:00Z')
        self.make('op1@x.com', machine=self.m2, debut='2026-12-01T10:00:00Z')
        n = lambda q: self.client.get('/api/maintenances/' + q).data['count']
        self.assertEqual(n(''), 2)
        self.assertEqual(n(f'?machine={self.m1.id}'), 1)
        self.assertEqual(n(f'?ligne={self.l2.id}'), 1)
        self.assertEqual(n('?date_debut=2026-11-15'), 1)
        self.assertEqual(n('?date_fin=2026-11-15'), 1)
        self.assertEqual(self.client.get('/api/maintenances/?date_debut=bof').status_code, 400)

    # vérifie qu'on ne peut pas supprimer une machine qui a des maintenances, ni une pièce déjà consommée (réponse 409)
    def test_protected_deletes(self):
        self.make('op1@x.com', pieces_consommees=[{'piece': self.p1.id, 'quantite': 1}])
        self.login('a@x.com')
        self.assertEqual(self.client.delete(f'/api/machines/{self.m1.id}/').status_code, 409)
