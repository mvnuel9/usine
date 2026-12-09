# importe APITestCase, la classe de base pour tester une API
from rest_framework.test import APITestCase

# importe les tables utilisées par les tests
from users.models import User
from .models import Equipe, Operateur

# crée un mot de passe valide réutilisé dans tous les tests
PWD = 'Str0ng-pass-123'


# crée un groupe de tests des équipes et des opérateurs
class EquipeTests(APITestCase):
    # prépare, avant chaque test, un admin, deux responsables d'équipe, un compte opérateur et deux équipes
    def setUp(self):
        self.admin = User.objects.create_user('a@x.com', 'admin', PWD, role=User.ADMIN)
        self.r1 = User.objects.create_user('r1@x.com', 'r1', PWD, role=User.RESP_EQUIPE)
        self.r2 = User.objects.create_user('r2@x.com', 'r2', PWD, role=User.RESP_EQUIPE)
        self.opu = User.objects.create_user('o@x.com', 'op', PWD, role=User.OPERATEUR)
        self.e1 = Equipe.objects.create(numero=1, libelle='Matin', responsable=self.r1)
        self.e2 = Equipe.objects.create(numero=2, libelle='Soir', responsable=self.r2)
        self.op1 = Operateur.objects.create(
            matricule='OP-001', nom='Dupont', prenom='Jean', date_entree='2024-01-15', equipe=self.e1)

    # crée une aide qui connecte le client de test avec l'email donné et enregistre son token
    def login(self, email):
        r = self.client.post('/api/auth/login/', {'email': email, 'password': PWD})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    # crée une aide qui renvoie les données d'un nouvel opérateur dans l'équipe donnée
    def data(self, equipe, matricule='OP-002'):
        return {'matricule': matricule, 'nom': 'Martin', 'prenom': 'Luc',
                'date_entree': '2025-03-01', 'equipe': equipe.id}

    # vérifie qu'il faut être connecté et que tout le personnel peut lire
    def test_read_rules(self):
        self.assertEqual(self.client.get('/api/operateurs/').status_code, 401)
        self.login('o@x.com')
        self.assertEqual(self.client.get('/api/equipes/').status_code, 200)
        self.assertEqual(self.client.get('/api/operateurs/').status_code, 200)

    # vérifie qu'un opérateur ne peut rien modifier
    def test_operateur_cannot_write(self):
        self.login('o@x.com')
        self.assertEqual(self.client.post('/api/operateurs/', self.data(self.e1)).status_code, 403)
        self.assertEqual(self.client.delete(f'/api/operateurs/{self.op1.id}/').status_code, 403)

    # vérifie que seul l'admin crée une équipe, et qu'un opérateur ne peut pas en être responsable
    def test_only_admin_creates_equipe(self):
        data = {'numero': 3, 'libelle': 'Nuit', 'responsable': self.r1.id}
        self.login('r1@x.com')
        self.assertEqual(self.client.post('/api/equipes/', data).status_code, 403)
        self.login('a@x.com')
        self.assertEqual(self.client.post('/api/equipes/', data).status_code, 201)
        bad = {'numero': 4, 'libelle': 'X', 'responsable': self.opu.id}
        self.assertEqual(self.client.post('/api/equipes/', bad).status_code, 400)

    # vérifie qu'un responsable modifie son équipe mais pas celle d'un autre, et ne peut pas la céder
    def test_resp_edits_only_own_equipe(self):
        self.login('r1@x.com')
        self.assertEqual(self.client.patch(f'/api/equipes/{self.e1.id}/', {'libelle': 'Matin 2'}).status_code, 200)
        self.assertEqual(self.client.patch(f'/api/equipes/{self.e2.id}/', {'libelle': 'Hack'}).status_code, 403)
        r = self.client.patch(f'/api/equipes/{self.e1.id}/', {'responsable': self.r2.id})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'un responsable gère les opérateurs de son équipe uniquement
    def test_resp_manages_only_own_operateurs(self):
        self.login('r1@x.com')
        self.assertEqual(self.client.post('/api/operateurs/', self.data(self.e1)).status_code, 201)
        self.assertEqual(self.client.post('/api/operateurs/', self.data(self.e2, 'OP-003')).status_code, 400)
        self.login('r2@x.com')
        self.assertEqual(self.client.delete(f'/api/operateurs/{self.op1.id}/').status_code, 403)

    # vérifie qu'on ne peut lier à un opérateur qu'un compte ayant le rôle operateur
    def test_user_link_requires_operateur_role(self):
        self.login('a@x.com')
        bad = dict(self.data(self.e1), user=self.r2.id)
        self.assertEqual(self.client.post('/api/operateurs/', bad).status_code, 400)
        good = dict(self.data(self.e1), user=self.opu.id)
        self.assertEqual(self.client.post('/api/operateurs/', good).status_code, 201)

    # vérifie qu'on ne peut pas supprimer une équipe qui a des opérateurs (réponse 409)
    def test_cannot_delete_equipe_with_operateurs(self):
        self.login('a@x.com')
        self.assertEqual(self.client.delete(f'/api/equipes/{self.e1.id}/').status_code, 409)
