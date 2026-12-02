# Mémoire : historique des demandes

Projet : gestion d'usine (backend Django REST Framework, frontend Vue). Ce fichier liste, dans l'ordre, ce qui a été demandé et ce qui a été fait.

## 1. Analyser le workspace et mettre en place l'authentification avec gestion des permissions, en corrigeant l'existant

**Demande :** analyser le projet, construire le système d'authentification avec permissions, corriger ce qui était déjà fait.

**Erreurs trouvées dans l'existant**
- `serializers.py` importait `django.contrib.serializers`, qui n'existe pas. Les serializers viennent de `rest_framework`.
- `ROLES` dans `models.py` mélangeait des tuples et des sets `{}`. Django attend des tuples `(valeur, libellé)`.
- `User(AbstractUser, PermissionsMixin)` : `PermissionsMixin` est déjà inclus dans `AbstractUser`.
- Aucun manager adapté à une connexion par email.
- `AUTH_USER_MODEL`, `rest_framework`, `simplejwt` et la configuration JWT absents de `settings.py`.
- `requirements.txt` encodé en UTF-16 (illisible par pip). Converti en UTF-8.
- L'ancien `UserCreateSerializer` laissait n'importe qui choisir son rôle, donc se déclarer admin.
- L'ancien serializer de mot de passe ne demandait pas l'ancien mot de passe et ne validait pas le nouveau.

**Ce qui a été mis en place**
- Connexion par email avec token JWT (`/api/auth/login/`, `/api/auth/refresh/`).
- `/api/auth/me/` : consulter et modifier son profil, sans pouvoir changer son rôle.
- `/api/auth/password/` : changer son mot de passe en donnant l'ancien.
- `/api/users/` : gestion des comptes, réservée aux admins. Le `DELETE` désactive le compte au lieu de le supprimer.
- `permissions.py` : permissions réutilisables basées sur le rôle.
- Administration Django adaptée, migration `0001_initial`, tests.
- Ajout de `__pycache__`, `*.pyc` et `db.sqlite3` au `.gitignore`.

## 2. Commenter chaque modification en expliquant pourquoi

**Demande :** commenter chaque modification avec la raison du changement.

Des commentaires de type AJOUT / CORRECTION / FAILLE CORRIGÉE ont été ajoutés dans chaque fichier modifié. Ils ont été remplacés ensuite par le style de la demande 5.

## 3. Vérifier si l'authentification correspond à l'énoncé

**Demande :** relire `projet_d_veloppement_d_application_isn3.md` et dire si le système est le bon.

**Constat**
- Le mécanisme (JWT, permissions par rôle) est bon.
- Le rôle `customer` n'a pas de sens : l'énoncé ne parle d'aucun client.
- Il manque les rôles de l'énoncé : responsable d'atelier, responsable d'équipe, opérateur.
- Le compte `User` n'est pas relié à l'entité Opérateur (matricule, nom, prénom, date d'entrée, équipe).
- Les permissions par objet (un responsable ne gère que son atelier ou son équipe) ne sont pas faisables tant que les modèles de l'énoncé n'existent pas.

## 4. Corriger le système selon l'énoncé

**Demande :** corriger, car le système doit suivre les spécifications du projet.

**Ce qui a été fait**
- Rôles remplacés par `admin`, `responsable_atelier`, `responsable_equipe` et `operateur`. Le rôle par défaut est `operateur`.
- Inscription publique supprimée : seul un admin crée les comptes (`POST /api/users/`).
- Nouvelles permissions : `IsAdmin`, `IsRespAtelier`, `IsRespEquipe`, `IsOperateur`, `IsManager`, `IsStaffProduction`.
- Migration régénérée et 6 tests passent.

## 5. Réécrire les commentaires de `models.py` « comme si on parlait au code »

**Demande :** supprimer les commentaires de `models.py` et les réécrire en s'adressant au code, avec ce modèle :

```python
# crée une table qui s'appelle User et qui prend en paramètre AbstractUser
class User(AbstractUser):
# crée un champ id qui sera un champ UUID et qui sera une clé primaire, qui aura un format d'écriture uuid4 et qui n'est pas modifiable
id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
```

Fait : chaque ligne de `models.py` a un commentaire dans ce style.

## 6. Étendre ce style à tous les fichiers et donner un avis

**Demande :** appliquer le même style aux autres fichiers et donner un avis sur cette méthode pour aider des juniors à comprendre.

**Fait :** `permissions.py`, `serializers.py`, `views.py`, `urls.py`, `admin.py`, `tests.py`, ainsi que les ajouts dans `settings.py` et `backend/urls.py`.

**Avis donné**
- Points forts : lecture facile pour un débutant, apprentissage du vocabulaire, adapté à un projet d'apprentissage.
- Limites : le commentaire répète le code sans dire pourquoi, il devient faux si le code change, le fichier s'allonge, et ce style ne se généralise pas à un projet d'équipe.
- Conseil : garder ce style pour apprendre, ajouter des commentaires « pourquoi », et documenter les choix de conception dans un document séparé.

## 7. Ajouter des commentaires « POURQUOI »

**Demande :** accepter la proposition d'ajouter les commentaires « pourquoi » aux endroits sensibles.

**Fait :** 19 commentaires `POURQUOI :` dans `models.py`, `serializers.py`, `views.py`, `permissions.py`, `urls.py` et `settings.py`. Ils expliquent entre autres le hachage du mot de passe, l'UUID, le rôle par défaut le moins puissant, le rôle absent du profil, la désactivation au lieu de la suppression et l'API fermée par défaut.

## Reste à faire

- Créer les modèles de l'énoncé : Atelier, Ligne, Équipe, Opérateur, Produit, Lot de production, Incident, Type d'incident, Machine, Maintenance, Pièce, Fournisseur, Nomenclature.
- Relier `Operateur` à `User`.
- Écrire les permissions par objet (un responsable d'atelier ne modifie que son atelier).
- Déplacer `SECRET_KEY` dans un fichier `.env`.
- Retirer du dépôt les fichiers déjà commités qui sont maintenant ignorés : `git rm -r --cached` sur `__pycache__` et `db.sqlite3`.
