# TODO

## Authentification (fait)
- [x] Modèle `User` avec connexion par email
- [x] Rôles : admin, responsable d'atelier, responsable d'équipe, opérateur
- [x] JWT (login, refresh), `/me`, changement de mot de passe
- [x] Gestion des comptes réservée aux admins (pas d'inscription publique)
- [x] Permissions par rôle réutilisables
- [x] Tests (6)

## Modèles de l'énoncé
- [ ] Atelier (numéro, libellé, un responsable)
- [ ] Ligne de fabrication (numéro, nombre d'opérateurs nécessaires, atelier)
- [ ] Produit (référence, désignation, prix de vente unitaire en FCFA, entier, stock)
- [ ] Équipe (numéro, libellé, un responsable)
- [ ] Opérateur (matricule, nom, prénom, date d'entrée, équipe) et lien avec `User`
- [ ] Lot de production (opérateurs, ligne, date, produit)
- [ ] Type d'incident (code, libellé)
- [ ] Incident (numéro, lot, type, temps d'arrêt)
- [ ] Machine (appartient à une ligne)
- [ ] Maintenance (machine, opérateurs, date et heure de début, durée)
- [ ] Pièce (référence, libellé, prix unitaire HT en FCFA, entier, stock)
- [ ] Pièces consommées pendant une maintenance
- [ ] Fournisseur (code, raison sociale, adresse, téléphone)
- [ ] Prix (FCFA, entier) et dates d'achat par pièce et fournisseur
- [ ] Nomenclature (pièce composée de pièces, avec quantité)

## Permissions par objet
- [ ] Un responsable d'atelier ne modifie que son atelier
- [ ] Un responsable d'équipe ne gère que son équipe
- [ ] Un opérateur ne modifie que ses propres maintenances

## API
- [ ] Serializers, vues et routes pour chaque modèle
- [ ] Tests des permissions de chaque vue

## Configuration et dépôt
- [ ] Déplacer `SECRET_KEY` dans un `.env`
- [ ] Retirer du dépôt les fichiers déjà suivis qui sont ignorés : `__pycache__`, `db.sqlite3`, `.md`
- [ ] Revoir la ligne `*` du `.gitignore` racine (elle ignore tous les nouveaux fichiers)

## Frontend
- [ ] Page de connexion (stockage des tokens)
- [ ] Routes protégées selon le rôle
- [ ] Écrans de gestion de l'usine

## Livrables du sujet
- [ ] Description textuelle (fonctionnelle) du projet
- [ ] Diagramme de cas d'utilisation global
- [ ] Diagramme de cas d'utilisation spécifique
- [ ] Scénario textuel du cas d'utilisation
- [ ] Diagramme de séquence
- [ ] Diagramme de classes

## Incohérences des diagrammes de cas d'utilisation (à corriger dans les diagrammes)
- [ ] Global : l'admin et la « Gestion des comptes » n'apparaissent pas
- [ ] Global : « Responsable » est le seul acteur de la production, mais le diagramme Production met l'Opérateur
- [ ] Global : « Gestionnaire des stocks » absent, alors qu'il est l'acteur des approvisionnements
- [ ] Incidents : l'acteur « Employé » n'existe pas, utiliser « Opérateur »
- [ ] Incidents : « Maintenir du lot de Production » n'a pas de sens (mettre « Rattacher au lot » ?)
- [ ] Incidents : « Décrire l'incident » demande un champ description absent de l'énoncé
- [ ] Incidents : le diagramme Production fait déclarer l'incident par l'opérateur, celui des incidents par le responsable d'atelier
- [ ] Approvisionnement : la flèche « extend » de « Signaler les pièces en rupture » est dans le mauvais sens
- [ ] Approvisionnement : « Afficher la création d'exemplaires de pièces » est confus (nomenclature ?)
- [ ] Ateliers : le cas « Gestion des ateliers » est dessiné comme un cas de plus au lieu d'un titre
- [ ] Ateliers : l'énoncé ne dit rien sur les machines, absentes de tous les diagrammes
