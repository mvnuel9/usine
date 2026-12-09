# Gestion d'usine

Application web de gestion d'une usine, réalisée pour le projet de développement d'application ISN3.

Elle gère les ateliers et leurs lignes de fabrication, les équipes et les opérateurs, la production (produits, lots, incidents), la maintenance des machines et le stock de pièces (fournisseurs, achats, nomenclature).

## Technologies

| Partie | Outils |
|---|---|
| Backend | Python 3, Django 6, Django REST Framework, JWT (simplejwt) |
| Base de données | SQLite par défaut, PostgreSQL en option |
| Frontend | SvelteKit (Svelte 5), TypeScript, Tailwind CSS |

## Organisation du dépôt

```
backend/            API Django
  backend/          réglages, routes principales, pagination, outils communs
  users/            comptes, rôles, connexion JWT
  atelier/          ateliers et lignes de fabrication
  equipe/           équipes et opérateurs
  production/       produits, lots, types d'incident, incidents
  stock/            pièces, fournisseurs, achats, nomenclature
  maintenance/      machines, maintenances, pièces consommées
frontend/           application SvelteKit
  src/lib/          appels à l'API, session, description des écrans
  src/routes/       pages (connexion, tableau de bord, listes, formulaires)
docs/
  DocAPI.html       documentation de l'API (s'ouvre dans un navigateur)
  httpie.json       collection de requêtes à importer dans HTTPie
```

## Installation

Il faut Python 3 et Node.js (version 22 ou plus récente).

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # sous Windows : venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # puis remplir les valeurs (voir plus bas)
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

L'API est disponible sur `http://127.0.0.1:8000/api/`.

Le compte créé avec `createsuperuser` a le rôle administrateur. C'est lui qui crée ensuite les autres comptes : il n'y a pas d'inscription publique.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

L'application est disponible sur `http://127.0.0.1:5173/`.

Si l'API ne tourne pas sur `http://127.0.0.1:8000/api`, créer un fichier `frontend/.env` avec son adresse :

```
VITE_API_URL=http://127.0.0.1:8001/api
```

## Configuration du backend (`backend/.env`)

| Variable | Rôle |
|---|---|
| `SECRET_KEY` | Clé secrète de Django. Obligatoire : le serveur refuse de démarrer sans elle. |
| `DEBUG` | `True` en développement, `False` en production. |
| `ALLOWED_HOSTS` | Noms d'hôte acceptés, séparés par des virgules. |
| `CORS_ALLOWED_ORIGINS` | Adresses du frontend autorisées à appeler l'API, séparées par des virgules. |
| `DATABASE_URL` | Base PostgreSQL, sous la forme `postgres://utilisateur:mot_de_passe@hôte:5432/base`. Laisser vide pour utiliser SQLite (`backend/db.sqlite3`). |

Pour générer une clé secrète :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Dans `DATABASE_URL`, un caractère spécial du mot de passe s'écrit en `%XX` (par exemple `@` devient `%40`). Après un changement de base, relancer `python manage.py migrate`.

## Rôles

| Rôle | Peut notamment |
|---|---|
| Administrateur | tout faire, gérer les comptes |
| Responsable d'atelier | gérer son atelier, ses lignes et ses machines |
| Responsable d'équipe | gérer son équipe et ses opérateurs |
| Opérateur | saisir des lots, des incidents et des maintenances |
| Gestionnaire de stock | gérer les pièces, les fournisseurs, les achats et la nomenclature |

Tous les rôles peuvent consulter les données. L'API vérifie aussi chaque objet : par exemple, un responsable d'atelier ne modifie que son propre atelier, et un opérateur ne modifie que ce qu'il a saisi.

## Règles de gestion

- Les prix sont en FCFA, en nombres entiers (sans décimales).
- Les temps d'arrêt et les durées de maintenance sont en minutes.
- Un achat ne peut être ni modifié ni supprimé. Il augmente le stock de la pièce.
- Une maintenance ne peut pas être supprimée. Les pièces consommées sont retirées du stock et ne se modifient plus après la création.
- Un élément encore utilisé ailleurs ne peut pas être supprimé (par exemple un atelier qui a encore des lignes).
- Supprimer un compte le désactive au lieu de l'effacer.

## API

- Connexion : `POST /api/auth/login/` avec `email` et `password`. La réponse contient un jeton `access` (valable 30 minutes) et un jeton `refresh` (valable 7 jours).
- Les autres routes demandent l'en-tête `Authorization: Bearer <access>`.
- Les listes sont paginées par 20 (paramètres `page` et `page_size`, 100 au maximum).

La liste complète des routes est dans `docs/DocAPI.html`. Pour tester l'API, importer `docs/httpie.json` dans HTTPie.

## Tests

```bash
cd backend
python manage.py test
```

Pour vérifier les types du frontend :

```bash
cd frontend
npm run check
```

## Convention de commentaires

Le code du backend est commenté comme si on parlait au code, pour qu'un développeur débutant comprenne chaque ligne :

```python
# crée un champ code qui sera un texte de 30 caractères maximum et qui doit être unique
code = models.CharField(max_length=30, unique=True)
```

Les choix de conception sont expliqués dans des commentaires qui commencent par `POURQUOI :`.
