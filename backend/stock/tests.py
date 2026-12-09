# importe APITestCase, la classe de base pour tester une API
from rest_framework.test import APITestCase

# importe les tables utilisées par les tests
from users.models import User
from .models import Achat, Fournisseur, Nomenclature, Piece

# crée un mot de passe valide réutilisé dans tous les tests
PWD = 'Str0ng-pass-123'


# crée un groupe de tests du stock
class StockTests(APITestCase):
    # prépare, avant chaque test, les comptes, un fournisseur et trois pièces
    def setUp(self):
        mk = lambda email, role: User.objects.create_user(email, email.split('@')[0], PWD, role=role)
        self.admin = mk('a@x.com', User.ADMIN)
        self.gest = mk('g@x.com', User.GESTIONNAIRE)
        self.ra = mk('ra@x.com', User.RESP_ATELIER)
        self.op = mk('op@x.com', User.OPERATEUR)
        self.f1 = Fournisseur.objects.create(code='F1', raison_sociale='Métal SA', adresse='Dakar', telephone='+221 77 000 00 00')
        self.f2 = Fournisseur.objects.create(code='F2', raison_sociale='Visserie SARL', adresse='Thiès', telephone='33 800 00 00')
        self.p1 = Piece.objects.create(reference='P1', libelle='Moteur', prix_unitaire_ht=50000, quantite_stock=5)
        self.p2 = Piece.objects.create(reference='P2', libelle='Courroie', prix_unitaire_ht=2500, quantite_stock=0)
        self.p3 = Piece.objects.create(reference='P3', libelle='Vis', prix_unitaire_ht=100, quantite_stock=200)

    # crée une aide qui connecte le client de test avec l'email donné et enregistre son token
    def login(self, email):
        r = self.client.post('/api/auth/login/', {'email': email, 'password': PWD})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    # crée une aide qui renvoie les données d'un achat
    def achat_data(self, piece=None, fournisseur=None, quantite=10, date='2026-12-01', prix=48000):
        return {'piece': (piece or self.p1).id, 'fournisseur': (fournisseur or self.f1).id,
                'prix_achat': prix, 'date_achat': date, 'quantite': quantite}

    # vérifie qu'il faut être connecté, et que tout le personnel peut lire (l'opérateur consulte la nomenclature)
    def test_read_rules(self):
        self.assertEqual(self.client.get('/api/pieces/').status_code, 401)
        self.login('op@x.com')
        for url in ('pieces', 'fournisseurs', 'achats', 'nomenclature'):
            self.assertEqual(self.client.get(f'/api/{url}/').status_code, 200)

    # vérifie que ni l'opérateur ni le responsable d'atelier ne peuvent écrire dans le stock
    def test_only_gestionnaire_and_admin_write(self):
        for email in ('op@x.com', 'ra@x.com'):
            self.login(email)
            self.assertEqual(self.client.post('/api/pieces/', {
                'reference': 'PX', 'libelle': 'X', 'prix_unitaire_ht': 10}).status_code, 403, email)
            self.assertEqual(self.client.post('/api/achats/', self.achat_data()).status_code, 403, email)
            self.assertEqual(self.client.post('/api/fournisseurs/', {
                'code': 'FX', 'raison_sociale': 'X', 'adresse': 'X', 'telephone': '1'}).status_code, 403, email)
        for email in ('g@x.com', 'a@x.com'):
            self.login(email)
            self.assertEqual(self.client.post('/api/fournisseurs/', {
                'code': 'F' + email[0], 'raison_sociale': 'X', 'adresse': 'X', 'telephone': '1'}).status_code, 201, email)

    # vérifie qu'un code de fournisseur ne peut pas être utilisé deux fois
    def test_fournisseur_code_unique(self):
        self.login('g@x.com')
        r = self.client.post('/api/fournisseurs/', {
            'code': 'F1', 'raison_sociale': 'X', 'adresse': 'X', 'telephone': '1'})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'on peut créer une pièce avec un stock de départ, mais pas modifier ce stock à la main ensuite
    def test_stock_cannot_be_edited_by_hand(self):
        self.login('g@x.com')
        r = self.client.post('/api/pieces/', {
            'reference': 'P9', 'libelle': 'Joint', 'prix_unitaire_ht': 300, 'quantite_stock': 8})
        self.assertEqual(r.status_code, 201)
        url = f'/api/pieces/{r.data["id"]}/'
        self.assertEqual(self.client.patch(url, {'quantite_stock': 99}).status_code, 400)
        self.assertEqual(self.client.patch(url, {'libelle': 'Joint torique'}).status_code, 200)

    # vérifie qu'un achat augmente le stock, enregistre l'auteur, et refuse les quantités invalides sans toucher au stock
    def test_achat_updates_stock(self):
        self.login('g@x.com')
        r = self.client.post('/api/achats/', self.achat_data(quantite=10))
        self.assertEqual(r.status_code, 201, r.data)
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.quantite_stock, 15)
        self.assertEqual(Achat.objects.get(pk=r.data['id']).enregistre_par, self.gest)
        for q in (0, -3):
            self.assertEqual(self.client.post('/api/achats/', self.achat_data(quantite=q)).status_code, 400)
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.quantite_stock, 15)

    # vérifie que les achats ne se modifient pas et ne se suppriment pas
    def test_achats_are_immutable(self):
        self.login('a@x.com')
        r = self.client.post('/api/achats/', self.achat_data())
        url = f'/api/achats/{r.data["id"]}/'
        self.assertEqual(self.client.patch(url, {'quantite': 1}).status_code, 405)
        self.assertEqual(self.client.delete(url).status_code, 405)

    # vérifie que le prix d'achat est un entier en FCFA (pas de décimales)
    def test_prix_achat_is_integer(self):
        self.login('g@x.com')
        self.assertEqual(self.client.post('/api/achats/', self.achat_data(prix=480.5)).status_code, 400)

    # vérifie le signalement des pièces en rupture (champ et filtre)
    def test_rupture(self):
        self.login('op@x.com')
        pieces = {p['reference']: p for p in self.client.get('/api/pieces/').data['results']}
        self.assertTrue(pieces['P2']['en_rupture'])
        self.assertFalse(pieces['P1']['en_rupture'])
        refs = lambda q: sorted(p['reference'] for p in self.client.get('/api/pieces/' + q).data['results'])
        self.assertEqual(refs('?rupture=true'), ['P2'])
        self.assertEqual(refs('?rupture=false'), ['P1', 'P3'])
        self.assertEqual(self.client.get('/api/pieces/?rupture=peut-etre').status_code, 400)

    # vérifie l'historique des achats : filtres par pièce, fournisseur et date, et refus d'une date invalide
    def test_achats_history(self):
        self.login('g@x.com')
        self.client.post('/api/achats/', self.achat_data(piece=self.p1, fournisseur=self.f1, date='2026-11-01'))
        self.client.post('/api/achats/', self.achat_data(piece=self.p3, fournisseur=self.f2, date='2026-12-01'))
        n = lambda q: self.client.get('/api/achats/' + q).data['count']
        self.assertEqual(n(''), 2)
        self.assertEqual(n(f'?piece={self.p1.id}'), 1)
        self.assertEqual(n(f'?fournisseur={self.f2.id}'), 1)
        self.assertEqual(n('?date_debut=2026-11-15'), 1)
        self.assertEqual(n('?date_fin=2026-11-15'), 1)
        self.assertEqual(self.client.get('/api/achats/?date_debut=bof').status_code, 400)

    # vérifie qu'on ne peut pas supprimer une pièce ou un fournisseur qui ont des achats (réponse 409)
    def test_protected_deletes(self):
        self.login('g@x.com')
        self.client.post('/api/achats/', self.achat_data())
        self.assertEqual(self.client.delete(f'/api/pieces/{self.p1.id}/').status_code, 409)
        self.assertEqual(self.client.delete(f'/api/fournisseurs/{self.f1.id}/').status_code, 409)

    # crée une aide qui ajoute une composition et renvoie la réponse
    def compose(self, composee, composant, quantite=2):
        return self.client.post('/api/nomenclature/', {
            'piece_composee': composee.id, 'piece_composant': composant.id, 'quantite': quantite})

    # vérifie qu'on peut composer une pièce, mais pas deux fois la même composition, ni avec une quantité nulle
    def test_nomenclature_basic(self):
        self.login('g@x.com')
        self.assertEqual(self.compose(self.p1, self.p3, 4).status_code, 201)
        self.assertEqual(self.compose(self.p1, self.p3, 5).status_code, 400)
        self.assertEqual(self.compose(self.p1, self.p2, 0).status_code, 400)
        self.login('op@x.com')
        r = self.client.get(f'/api/nomenclature/?piece={self.p1.id}')
        self.assertEqual([x['quantite'] for x in r.data['results']], [4])

    # vérifie qu'une pièce ne peut pas se contenir elle-même, directement ou en passant par d'autres pièces
    def test_nomenclature_refuses_loops(self):
        self.login('g@x.com')
        self.assertEqual(self.compose(self.p1, self.p1).status_code, 400)
        self.assertEqual(self.compose(self.p1, self.p2).status_code, 201)
        self.assertEqual(self.compose(self.p2, self.p1).status_code, 400)
        self.assertEqual(self.compose(self.p2, self.p3).status_code, 201)
        self.assertEqual(self.compose(self.p3, self.p1).status_code, 400)
        self.assertEqual(Nomenclature.objects.count(), 2)
