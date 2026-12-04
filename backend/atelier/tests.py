# importe APITestCase, la classe de base pour tester une API
from rest_framework.test import APITestCase

# importe les tables utilisées par les tests
from users.models import User
from .models import Atelier, Ligne

# crée un mot de passe valide réutilisé dans tous les tests
PWD = 'Str0ng-pass-123'


# crée un groupe de tests des ateliers et des lignes
class AtelierTests(APITestCase):
    # prépare, avant chaque test, un admin, deux responsables d'atelier, un opérateur et deux ateliers
    def setUp(self):
        self.admin = User.objects.create_user('a@x.com', 'admin', PWD, role=User.ADMIN)
        self.r1 = User.objects.create_user('r1@x.com', 'r1', PWD, role=User.RESP_ATELIER)
        self.r2 = User.objects.create_user('r2@x.com', 'r2', PWD, role=User.RESP_ATELIER)
        self.op = User.objects.create_user('o@x.com', 'op', PWD, role=User.OPERATEUR)
        self.at1 = Atelier.objects.create(numero=1, libelle='Montage', responsable=self.r1)
        self.at2 = Atelier.objects.create(numero=2, libelle='Peinture', responsable=self.r2)
        self.ligne1 = Ligne.objects.create(numero=10, nb_operateurs=4, atelier=self.at1)

    # crée une aide qui connecte le client de test avec l'email donné et enregistre son token
    def login(self, email):
        r = self.client.post('/api/auth/login/', {'email': email, 'password': PWD})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    # vérifie qu'il faut être connecté pour lire les ateliers
    def test_requires_auth(self):
        self.assertEqual(self.client.get('/api/ateliers/').status_code, 401)

    # vérifie que tout le personnel peut lire les ateliers
    def test_operateur_can_read(self):
        self.login('o@x.com')
        self.assertEqual(self.client.get('/api/ateliers/').status_code, 200)
        self.assertEqual(self.client.get('/api/lignes/').status_code, 200)

    # vérifie qu'un opérateur ne peut rien modifier
    def test_operateur_cannot_write(self):
        self.login('o@x.com')
        self.assertEqual(self.client.patch(f'/api/ateliers/{self.at1.id}/', {'libelle': 'X'}).status_code, 403)
        self.assertEqual(self.client.delete(f'/api/lignes/{self.ligne1.id}/').status_code, 403)

    # vérifie que l'admin et le responsable d'atelier peuvent créer un atelier, mais pas les autres rôles
    def test_who_creates_atelier(self):
        data = {'numero': 3, 'libelle': 'Soudure', 'responsable': self.r1.id}
        self.login('o@x.com')
        self.assertEqual(self.client.post('/api/ateliers/', data).status_code, 403)
        self.login('a@x.com')
        self.assertEqual(self.client.post('/api/ateliers/', data).status_code, 201)

    # vérifie qu'un responsable crée un atelier à son nom, sans pouvoir en nommer un autre responsable
    def test_resp_creates_atelier_for_himself(self):
        self.login('r1@x.com')
        r = self.client.post('/api/ateliers/', {'numero': 5, 'libelle': 'Test'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Atelier.objects.get(numero=5).responsable, self.r1)
        r = self.client.post('/api/ateliers/', {'numero': 6, 'libelle': 'T', 'responsable': self.r2.id})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'un admin doit préciser le responsable à la création
    def test_admin_must_give_responsable(self):
        self.login('a@x.com')
        self.assertEqual(self.client.post('/api/ateliers/', {'numero': 7, 'libelle': 'T'}).status_code, 400)

    # vérifie qu'un responsable supprime son atelier (sans lignes) mais pas celui d'un autre
    def test_resp_deletes_only_own_atelier(self):
        self.login('r2@x.com')
        self.assertEqual(self.client.delete(f'/api/ateliers/{self.at1.id}/').status_code, 403)
        self.assertEqual(self.client.delete(f'/api/ateliers/{self.at2.id}/').status_code, 204)

    # vérifie qu'on ne peut pas désigner un opérateur comme responsable
    def test_responsable_must_have_role(self):
        self.login('a@x.com')
        r = self.client.post('/api/ateliers/', {'numero': 3, 'libelle': 'S', 'responsable': self.op.id})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'un responsable modifie son atelier mais pas celui d'un autre
    def test_resp_edits_only_own_atelier(self):
        self.login('r1@x.com')
        self.assertEqual(self.client.patch(f'/api/ateliers/{self.at1.id}/', {'libelle': 'Montage 2'}).status_code, 200)
        self.assertEqual(self.client.patch(f'/api/ateliers/{self.at2.id}/', {'libelle': 'Hack'}).status_code, 403)

    # vérifie qu'un responsable ne peut pas céder son atelier
    def test_resp_cannot_change_responsable(self):
        self.login('r1@x.com')
        r = self.client.patch(f'/api/ateliers/{self.at1.id}/', {'responsable': self.r2.id})
        self.assertEqual(r.status_code, 400)

    # vérifie qu'un responsable gère les lignes de son atelier uniquement
    def test_resp_manages_only_own_lignes(self):
        self.login('r1@x.com')
        ok = self.client.post('/api/lignes/', {'numero': 11, 'nb_operateurs': 2, 'atelier': self.at1.id})
        self.assertEqual(ok.status_code, 201)
        ko = self.client.post('/api/lignes/', {'numero': 12, 'nb_operateurs': 2, 'atelier': self.at2.id})
        self.assertEqual(ko.status_code, 400)
        self.login('r2@x.com')
        self.assertEqual(self.client.delete(f'/api/lignes/{self.ligne1.id}/').status_code, 403)

    # vérifie qu'on ne peut pas supprimer un atelier qui a des lignes (réponse 409 claire et non une erreur 500)
    def test_cannot_delete_atelier_with_lignes(self):
        self.login('a@x.com')
        self.assertEqual(self.client.delete(f'/api/ateliers/{self.at1.id}/').status_code, 409)
        self.assertTrue(Atelier.objects.filter(pk=self.at1.pk).exists())
