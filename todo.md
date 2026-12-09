# TODO

## Authentification (fait)
- [x] Modèle `User` avec connexion par email
- [x] Rôles : admin, responsable d'atelier, responsable d'équipe, opérateur
- [x] JWT (login, refresh), `/me`, changement de mot de passe
- [x] Gestion des comptes réservée aux admins (pas d'inscription publique)
- [x] Permissions par rôle réutilisables
- [x] Tests (6)

## Modèles de l'énoncé
- [x] Atelier (numéro, libellé, un responsable)
- [x] Ligne de fabrication (numéro, nombre d'opérateurs nécessaires, atelier)
- [x] Produit (référence, désignation, prix de vente unitaire en FCFA, entier, stock)
- [x] Équipe (numéro, libellé, un responsable)
- [x] Opérateur (matricule, nom, prénom, date d'entrée, équipe) et lien avec `User`
- [x] Lot de production (opérateurs, ligne, date, produit)
- [x] Type d'incident (code, libellé)
- [x] Incident (numéro, lot, type, temps d'arrêt)
- [x] Machine (appartient à une ligne)
- [x] Maintenance (machine, opérateurs, date et heure de début, durée)
- [x] Pièce (référence, libellé, prix unitaire HT en FCFA, entier, stock)
- [x] Pièces consommées pendant une maintenance
- [x] Fournisseur (code, raison sociale, adresse, téléphone)
- [x] Prix (FCFA, entier) et dates d'achat par pièce et fournisseur
- [x] Nomenclature (pièce composée de pièces, avec quantité)

## Permissions par objet
- [x] Un responsable d'atelier ne modifie que son atelier
- [x] Un responsable d'équipe ne gère que son équipe
- [x] Un opérateur ne modifie que ses propres maintenances

## API
- [x] Serializers, vues et routes pour chaque modèle
- [x] Tests des permissions de chaque vue

## Configuration et dépôt
- [x] Déplacer `SECRET_KEY` dans un `.env`
- [x] Retirer du dépôt les fichiers déjà suivis qui sont ignorés : `__pycache__`, `db.sqlite3`, `.md`
- [x] Revoir la ligne `*` du `.gitignore` racine (elle ignore tous les nouveaux fichiers)

## Frontend
- [x] Page de connexion (stockage des tokens)
- [x] Routes protégées selon le rôle
- [x] Écrans de gestion de l'usine


