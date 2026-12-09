import type { Role } from './auth.svelte.ts';

export type Colonne = { cle: string; titre: string };

// un champ de formulaire ; relation = chemin de l'API qui fournit la liste des choix
export type Champ = {
	cle: string;
	titre: string;
	type: 'text' | 'number' | 'date' | 'datetime' | 'select' | 'relation' | 'multi' | 'password' | 'bool' | 'lignes';
	requis?: boolean;
	relation?: string;
	// POURQUOI : le backend n'accepte comme responsable qu'un compte du bon rôle ; on ne propose donc que ceux-là
	roleRelation?: Role;
	choix?: [string, string][];
	// POURQUOI : certains champs n'existent qu'à la création (mot de passe) ou ne se modifient plus après (pièces consommées)
	seulement?: 'creation' | 'edition';
};

export type Ressource = {
	chemin: string;
	titre: string;
	groupe: string;
	colonnes: Colonne[];
	champs: Champ[];
	roles?: Role[];
};

const ETATS: [string, string][] = [['en_service', 'En service'], ['a_retirer', 'À retirer'], ['hors_service', 'Hors service']];
const ROLES: [string, string][] = [
	['admin', 'Administrateur'],
	['responsable_atelier', "Responsable d'atelier"],
	['responsable_equipe', "Responsable d'équipe"],
	['operateur', 'Opérateur'],
	['gestionnaire_stock', 'Gestionnaire de stock']
];

// POURQUOI : une seule liste décrit chaque écran (tableau + formulaire) ; ajouter une ressource = ajouter un bloc ici
// roles absent = visible par tous les utilisateurs connectés (comme côté API)
export const RESSOURCES: Ressource[] = [
	{
		chemin: 'ateliers', titre: 'Ateliers', groupe: 'Organisation',
		colonnes: [{ cle: 'numero', titre: 'N°' }, { cle: 'libelle', titre: 'Libellé' }, { cle: 'responsable', titre: 'Responsable' }],
		champs: [
			{ cle: 'numero', titre: 'Numéro', type: 'number', requis: true },
			{ cle: 'libelle', titre: 'Libellé', type: 'text', requis: true },
			{ cle: 'responsable', titre: 'Responsable', type: 'relation', relation: 'users', roleRelation: 'responsable_atelier', requis: true }
		]
	},
	{
		chemin: 'lignes', titre: 'Lignes', groupe: 'Organisation',
		colonnes: [{ cle: 'numero', titre: 'N°' }, { cle: 'nb_operateurs', titre: 'Opérateurs requis' }, { cle: 'atelier', titre: 'Atelier' }],
		champs: [
			{ cle: 'numero', titre: 'Numéro', type: 'number', requis: true },
			{ cle: 'nb_operateurs', titre: "Nombre d'opérateurs nécessaires", type: 'number', requis: true },
			{ cle: 'atelier', titre: 'Atelier', type: 'relation', relation: 'ateliers', requis: true }
		]
	},
	{
		chemin: 'equipes', titre: 'Équipes', groupe: 'Organisation',
		colonnes: [{ cle: 'numero', titre: 'N°' }, { cle: 'libelle', titre: 'Libellé' }, { cle: 'responsable', titre: 'Responsable' }],
		champs: [
			{ cle: 'numero', titre: 'Numéro', type: 'number', requis: true },
			{ cle: 'libelle', titre: 'Libellé', type: 'text', requis: true },
			{ cle: 'responsable', titre: 'Responsable', type: 'relation', relation: 'users', roleRelation: 'responsable_equipe', requis: true }
		]
	},
	{
		chemin: 'operateurs', titre: 'Opérateurs', groupe: 'Organisation',
		colonnes: [{ cle: 'matricule', titre: 'Matricule' }, { cle: 'nom', titre: 'Nom' }, { cle: 'prenom', titre: 'Prénom' }, { cle: 'date_entree', titre: "Date d'entrée" }, { cle: 'equipe', titre: 'Équipe' }],
		champs: [
			{ cle: 'matricule', titre: 'Matricule', type: 'text', requis: true },
			{ cle: 'nom', titre: 'Nom', type: 'text', requis: true },
			{ cle: 'prenom', titre: 'Prénom', type: 'text', requis: true },
			{ cle: 'date_entree', titre: "Date d'entrée", type: 'date', requis: true },
			{ cle: 'equipe', titre: 'Équipe', type: 'relation', relation: 'equipes', requis: true },
			{ cle: 'user', titre: 'Compte utilisateur', type: 'relation', relation: 'users', roleRelation: 'operateur' }
		]
	},
	{
		chemin: 'produits', titre: 'Produits', groupe: 'Production',
		colonnes: [{ cle: 'reference', titre: 'Référence' }, { cle: 'designation', titre: 'Désignation' }, { cle: 'prix_vente', titre: 'Prix (FCFA)' }, { cle: 'quantite_stock', titre: 'Stock' }],
		champs: [
			{ cle: 'reference', titre: 'Référence', type: 'text', requis: true },
			{ cle: 'designation', titre: 'Désignation', type: 'text', requis: true },
			{ cle: 'prix_vente', titre: 'Prix de vente (FCFA)', type: 'number', requis: true },
			{ cle: 'quantite_stock', titre: 'Quantité en stock', type: 'number' }
		]
	},
	{
		chemin: 'lots', titre: 'Lots de production', groupe: 'Production',
		colonnes: [{ cle: 'numero', titre: 'N°' }, { cle: 'date_production', titre: 'Date' }, { cle: 'ligne', titre: 'Ligne' }, { cle: 'produit', titre: 'Produit' }],
		champs: [
			{ cle: 'numero', titre: 'Numéro', type: 'number', requis: true },
			{ cle: 'date_production', titre: 'Date de production', type: 'date', requis: true },
			{ cle: 'ligne', titre: 'Ligne', type: 'relation', relation: 'lignes', requis: true },
			{ cle: 'produit', titre: 'Produit', type: 'relation', relation: 'produits', requis: true },
			{ cle: 'ouvriers', titre: 'Ouvriers', type: 'multi', relation: 'operateurs', requis: true }
		]
	},
	{
		chemin: 'types-incident', titre: "Types d'incident", groupe: 'Production',
		colonnes: [{ cle: 'code', titre: 'Code' }, { cle: 'libelle', titre: 'Libellé' }],
		champs: [
			{ cle: 'code', titre: 'Code', type: 'text', requis: true },
			{ cle: 'libelle', titre: 'Libellé', type: 'text', requis: true }
		]
	},
	{
		chemin: 'incidents', titre: 'Incidents', groupe: 'Production',
		colonnes: [{ cle: 'numero', titre: 'N°' }, { cle: 'lot', titre: 'Lot' }, { cle: 'type_incident', titre: 'Type' }, { cle: 'temps_arret', titre: 'Arrêt (min)' }],
		champs: [
			{ cle: 'numero', titre: 'Numéro', type: 'number', requis: true },
			{ cle: 'lot', titre: 'Lot', type: 'relation', relation: 'lots', requis: true },
			{ cle: 'type_incident', titre: "Type d'incident", type: 'relation', relation: 'types-incident', requis: true },
			{ cle: 'temps_arret', titre: "Temps d'arrêt (minutes)", type: 'number', requis: true }
		]
	},
	{
		chemin: 'machines', titre: 'Machines', groupe: 'Maintenance',
		colonnes: [{ cle: 'code', titre: 'Code' }, { cle: 'designation', titre: 'Désignation' }, { cle: 'numero_modele', titre: 'Modèle' }, { cle: 'etat', titre: 'État' }, { cle: 'ligne', titre: 'Ligne' }],
		champs: [
			{ cle: 'code', titre: 'Code', type: 'text', requis: true },
			{ cle: 'designation', titre: 'Désignation', type: 'text', requis: true },
			{ cle: 'numero_modele', titre: 'Numéro de modèle', type: 'text', requis: true },
			{ cle: 'date_fabrication', titre: 'Date de fabrication', type: 'date', requis: true },
			{ cle: 'etat', titre: 'État', type: 'select', choix: ETATS },
			{ cle: 'ligne', titre: 'Ligne', type: 'relation', relation: 'lignes', requis: true }
		]
	},
	{
		chemin: 'maintenances', titre: 'Maintenances', groupe: 'Maintenance',
		colonnes: [{ cle: 'machine', titre: 'Machine' }, { cle: 'debut', titre: 'Début' }, { cle: 'duree', titre: 'Durée (min)' }, { cle: 'etat_constate', titre: 'État constaté' }],
		champs: [
			{ cle: 'machine', titre: 'Machine', type: 'relation', relation: 'machines', requis: true },
			{ cle: 'debut', titre: 'Début', type: 'datetime', requis: true },
			{ cle: 'duree', titre: 'Durée (minutes)', type: 'number', requis: true },
			{ cle: 'operateurs', titre: 'Opérateurs', type: 'multi', relation: 'operateurs', requis: true },
			{ cle: 'etat_constate', titre: 'État constaté', type: 'select', choix: ETATS },
			{ cle: 'pieces_consommees', titre: 'Pièces consommées', type: 'lignes', relation: 'pieces', seulement: 'creation' }
		]
	},
	{
		chemin: 'pieces', titre: 'Pièces', groupe: 'Stock',
		colonnes: [{ cle: 'reference', titre: 'Référence' }, { cle: 'libelle', titre: 'Libellé' }, { cle: 'prix_unitaire_ht', titre: 'Prix HT (FCFA)' }, { cle: 'quantite_stock', titre: 'Stock' }],
		champs: [
			{ cle: 'reference', titre: 'Référence', type: 'text', requis: true },
			{ cle: 'libelle', titre: 'Libellé', type: 'text', requis: true },
			{ cle: 'prix_unitaire_ht', titre: 'Prix unitaire HT (FCFA)', type: 'number', requis: true },
			{ cle: 'quantite_stock', titre: 'Quantité en stock', type: 'number' }
		]
	},
	{
		chemin: 'fournisseurs', titre: 'Fournisseurs', groupe: 'Stock',
		colonnes: [{ cle: 'code', titre: 'Code' }, { cle: 'raison_sociale', titre: 'Raison sociale' }, { cle: 'telephone', titre: 'Téléphone' }],
		champs: [
			{ cle: 'code', titre: 'Code', type: 'text', requis: true },
			{ cle: 'raison_sociale', titre: 'Raison sociale', type: 'text', requis: true },
			{ cle: 'adresse', titre: 'Adresse', type: 'text', requis: true },
			{ cle: 'telephone', titre: 'Téléphone', type: 'text', requis: true }
		]
	},
	{
		chemin: 'achats', titre: 'Achats', groupe: 'Stock',
		colonnes: [{ cle: 'piece', titre: 'Pièce' }, { cle: 'fournisseur', titre: 'Fournisseur' }, { cle: 'prix_achat', titre: 'Prix (FCFA)' }, { cle: 'date_achat', titre: 'Date' }, { cle: 'quantite', titre: 'Qté' }],
		champs: [
			{ cle: 'piece', titre: 'Pièce', type: 'relation', relation: 'pieces', requis: true },
			{ cle: 'fournisseur', titre: 'Fournisseur', type: 'relation', relation: 'fournisseurs', requis: true },
			{ cle: 'prix_achat', titre: "Prix d'achat (FCFA)", type: 'number', requis: true },
			{ cle: 'date_achat', titre: "Date d'achat", type: 'date', requis: true },
			{ cle: 'quantite', titre: 'Quantité', type: 'number', requis: true }
		]
	},
	{
		chemin: 'nomenclature', titre: 'Nomenclature', groupe: 'Stock',
		colonnes: [{ cle: 'piece_composee', titre: 'Pièce composée' }, { cle: 'piece_composant', titre: 'Composant' }, { cle: 'quantite', titre: 'Quantité' }],
		champs: [
			{ cle: 'piece_composee', titre: 'Pièce composée', type: 'relation', relation: 'pieces', requis: true },
			{ cle: 'piece_composant', titre: 'Pièce composant', type: 'relation', relation: 'pieces', requis: true },
			{ cle: 'quantite', titre: 'Quantité', type: 'number', requis: true }
		]
	},
	{
		chemin: 'users', titre: 'Comptes', groupe: 'Administration', roles: ['admin'],
		colonnes: [{ cle: 'email', titre: 'Email' }, { cle: 'username', titre: "Nom d'utilisateur" }, { cle: 'role', titre: 'Rôle' }],
		champs: [
			{ cle: 'email', titre: 'Email', type: 'text', requis: true },
			{ cle: 'username', titre: "Nom d'utilisateur", type: 'text', requis: true },
			{ cle: 'password', titre: 'Mot de passe', type: 'password', requis: true, seulement: 'creation' },
			{ cle: 'role', titre: 'Rôle', type: 'select', choix: ROLES, requis: true },
			{ cle: 'is_active', titre: 'Compte actif', type: 'bool', seulement: 'edition' }
		]
	}
];

// texte affiché pour un objet de l'API dans une liste de choix
export function etiquette(chemin: string, o: Record<string, any>, ateliers?: Record<string, string>): string {
	switch (chemin) {
		case 'users': return `${o.username} (${o.email})`;
		case 'ateliers': case 'equipes': return `${o.numero} - ${o.libelle}`;
		case 'lignes': return `Ligne ${o.numero} (${ateliers?.[String(o.atelier)] ?? `atelier ${o.atelier}`})`;
		case 'operateurs': return `${o.matricule} - ${o.nom} ${o.prenom}`;
		case 'produits': case 'pieces': return `${o.reference} - ${o.designation ?? o.libelle}`;
		case 'lots': return `Lot ${o.numero} (${o.date_production})`;
		case 'types-incident': return `${o.code} - ${o.libelle}`;
		case 'machines': return `${o.code} - ${o.designation}`;
		case 'fournisseurs': return `${o.code} - ${o.raison_sociale}`;
		default: return String(o.id);
	}
}

// POURQUOI : ces droits reprennent les permissions du backend pour masquer les boutons inutiles ;
// ce n'est qu'un confort, c'est toujours l'API qui décide (et qui vérifie aussi l'atelier ou l'auteur de chaque objet)
const ADMIN: Role[] = ['admin'];
const RESP_ATELIER: Role[] = ['admin', 'responsable_atelier'];
const GESTION: Role[] = ['admin', 'responsable_atelier', 'responsable_equipe'];
const SAISIE: Role[] = [...GESTION, 'operateur'];
const STOCK: Role[] = ['admin', 'gestionnaire_stock'];

type Droits = { creation: Role[]; modification: Role[]; suppression: Role[] };
const DROITS: Record<string, Droits> = {
	ateliers: { creation: RESP_ATELIER, modification: RESP_ATELIER, suppression: RESP_ATELIER },
	lignes: { creation: RESP_ATELIER, modification: RESP_ATELIER, suppression: RESP_ATELIER },
	equipes: { creation: ADMIN, modification: ['admin', 'responsable_equipe'], suppression: ADMIN },
	operateurs: { creation: ['admin', 'responsable_equipe'], modification: ['admin', 'responsable_equipe'], suppression: ['admin', 'responsable_equipe'] },
	produits: { creation: GESTION, modification: GESTION, suppression: GESTION },
	'types-incident': { creation: GESTION, modification: GESTION, suppression: GESTION },
	lots: { creation: SAISIE, modification: SAISIE, suppression: SAISIE },
	incidents: { creation: SAISIE, modification: SAISIE, suppression: SAISIE },
	machines: { creation: RESP_ATELIER, modification: RESP_ATELIER, suppression: RESP_ATELIER },
	// une maintenance ne se supprime pas : on garde l'historique
	maintenances: { creation: SAISIE, modification: SAISIE, suppression: [] },
	pieces: { creation: STOCK, modification: STOCK, suppression: STOCK },
	fournisseurs: { creation: STOCK, modification: STOCK, suppression: STOCK },
	nomenclature: { creation: STOCK, modification: STOCK, suppression: STOCK },
	// un achat est immuable : ni modification ni suppression
	achats: { creation: STOCK, modification: [], suppression: [] },
	// supprimer un compte revient à le désactiver
	users: { creation: ADMIN, modification: ADMIN, suppression: ADMIN }
};

export function peut(chemin: string, action: keyof Droits, role?: Role): boolean {
	return !!role && !!DROITS[chemin]?.[action].includes(role);
}
