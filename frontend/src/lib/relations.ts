import { api } from './api.ts';
import { etiquette } from './ressources.ts';

// charge les éléments d'une ressource sous la forme { id, texte } pour les listes de choix et l'affichage des libellés
// POURQUOI : page_size=100 est le maximum de l'API ; au-delà, la liste serait tronquée
// POURQUOI : si l'accès est refusé (ex. liste des comptes pour un non-admin), on renvoie une liste vide au lieu de bloquer l'écran
export async function chargerOptions(rel: string, role?: string): Promise<{ id: any; texte: string }[]> {
	try {
		const d = await api(`/${rel}/?page_size=100`);
		// POURQUOI : une ligne est identifiée par son atelier ; on charge les ateliers pour afficher leur libellé au lieu de leur id
		let ateliers: Record<string, string> | undefined;
		if (rel === 'lignes') {
			const a = await api('/ateliers/?page_size=100').catch(() => ({ results: [] }));
			ateliers = Object.fromEntries(a.results.map((x: any) => [String(x.id), x.libelle]));
		}
		return d.results.filter((o: any) => !role || o.role === role).map((o: any) => ({ id: o.id, texte: etiquette(rel, o, ateliers) }));
	} catch {
		return [];
	}
}
