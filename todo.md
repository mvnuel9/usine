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
- [ ] Produit (référence, désignation, prix de vente unitaire, stock)
- [ ] Équipe (numéro, libellé, un responsable)
- [ ] Opérateur (matricule, nom, prénom, date d'entrée, équipe) et lien avec `User`
- [ ] Lot de production (opérateurs, ligne, date, produit)
- [ ] Type d'incident (code, libellé)
- [ ] Incident (numéro, lot, type, temps d'arrêt)
- [ ] Machine (appartient à une ligne)
- [ ] Maintenance (machine, opérateurs, date et heure de début, durée)
- [ ] Pièce (référence, libellé, prix unitaire HT, stock)
- [ ] Pièces consommées pendant une maintenance
- [ ] Fournisseur (code, raison sociale, adresse, téléphone)
- [ ] Prix et dates d'achat par pièce et fournisseur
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
