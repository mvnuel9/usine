import { api, jetons } from './api.ts';

export type Role = 'admin' | 'responsable_atelier' | 'responsable_equipe' | 'operateur' | 'gestionnaire_stock';
export type Utilisateur = { id: string; email: string; username: string; role: Role };

export const LIBELLES_ROLE: Record<Role, string> = {
	admin: 'Administrateur',
	responsable_atelier: "Responsable d'atelier",
	responsable_equipe: "Responsable d'équipe",
	operateur: 'Opérateur',
	gestionnaire_stock: 'Gestionnaire de stock'
};

// état partagé de la session (rune $state : l'interface se met à jour toute seule)
export const session = $state<{ user: Utilisateur | null; pret: boolean }>({ user: null, pret: false });

// POURQUOI : au chargement de l'application on redemande /auth/me ; si le jeton est mort, on reste déconnecté
export async function chargerSession() {
	if (jetons.access()) {
		try {
			session.user = await api<Utilisateur>('/auth/me/');
		} catch {
			jetons.effacer();
		}
	}
	session.pret = true;
}

export async function connexion(email: string, password: string) {
	const t = await api<{ access: string; refresh: string }>('/auth/login/', {
		method: 'POST',
		body: JSON.stringify({ email, password })
	});
	jetons.enregistrer(t.access, t.refresh);
	session.user = await api<Utilisateur>('/auth/me/');
}

export function deconnexion() {
	jetons.effacer();
	session.user = null;
}
