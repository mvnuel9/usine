# importe APITestCase, la classe de base pour tester une API
from rest_framework.test import APITestCase

# importe la table User
from .models import User

# crée un mot de passe valide réutilisé dans tous les tests
PWD = 'Str0ng-pass-123'


# crée un groupe de tests d'authentification
class AuthTests(APITestCase):
    # prépare, avant chaque test, un admin et un opérateur
    def setUp(self):
        self.admin = User.objects.create_user('a@x.com', 'admin', PWD, role=User.ADMIN)
        self.op = User.objects.create_user('o@x.com', 'op', PWD, role=User.OPERATEUR)

    # crée une aide qui connecte le client de test avec l'email donné et enregistre son token
    def login(self, email):
        r = self.client.post('/api/auth/login/', {'email': email, 'password': PWD})
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    # vérifie que l'inscription publique n'existe plus
    def test_no_public_registration(self):
        # tente de s'inscrire : la route doit être introuvable (404)
        r = self.client.post('/api/auth/register/', {
            'email': 'n@x.com', 'username': 'n', 'password': PWD})
        self.assertEqual(r.status_code, 404)

    # vérifie qu'un admin peut créer un compte avec un rôle précis
    def test_admin_creates_account_with_role(self):
        self.login('a@x.com')
        r = self.client.post('/api/users/', {
            'email': 'r@x.com', 'username': 'r', 'password': PWD,
            'role': User.RESP_ATELIER})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(User.objects.get(email='r@x.com').role, User.RESP_ATELIER)

    # vérifie que /me exige d'être connecté et renvoie le bon rôle
    def test_me_requires_auth(self):
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 401)
        self.login('o@x.com')
        self.assertEqual(self.client.get('/api/auth/me/').data['role'], User.OPERATEUR)

    # vérifie que seul l'admin accède à la gestion des comptes (les autres rôles reçoivent 403)
    def test_user_management_admin_only(self):
        for role in (User.OPERATEUR, User.RESP_ATELIER, User.RESP_EQUIPE, User.GESTIONNAIRE):
            User.objects.filter(pk=self.op.pk).update(role=role)
            self.login('o@x.com')
            self.assertEqual(self.client.get('/api/users/').status_code, 403)
        self.login('a@x.com')
        self.assertEqual(self.client.get('/api/users/').status_code, 200)

    # vérifie qu'on ne peut pas se donner le rôle admin via /me
    def test_cannot_escalate_role_via_me(self):
        self.login('o@x.com')
        self.client.patch('/api/auth/me/', {'role': User.ADMIN})
        self.op.refresh_from_db()
        self.assertEqual(self.op.role, User.OPERATEUR)

    # vérifie qu'un mauvais ancien mot de passe est refusé (400) et qu'un bon changement réussit (204)
    def test_password_change(self):
        self.login('o@x.com')
        r = self.client.post('/api/auth/password/', {
            'old_password': 'wrong', 'new_password': 'Another-pass-456'})
        self.assertEqual(r.status_code, 400)
        r = self.client.post('/api/auth/password/', {
            'old_password': PWD, 'new_password': 'Another-pass-456'})
        self.assertEqual(r.status_code, 204)

    # vérifie que les listes sont paginées, avec une taille de page personnalisable mais plafonnée
    def test_lists_are_paginated(self):
        for i in range(25):
            User.objects.create_user(f'u{i}@x.com', f'u{i}', PWD)
        self.login('a@x.com')
        r = self.client.get('/api/users/')
        self.assertEqual(r.data['count'], 27)
        self.assertEqual(len(r.data['results']), 20)
        self.assertIsNotNone(r.data['next'])
        self.assertEqual(len(self.client.get('/api/users/?page_size=5').data['results']), 5)
        self.assertEqual(len(self.client.get('/api/users/?page_size=1000').data['results']), 27)
