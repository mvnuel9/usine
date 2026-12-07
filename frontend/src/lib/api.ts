// adresse de l'API Django, modifiable avec VITE_API_URL dans frontend/.env
export const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api';

// POURQUOI : l'API utilise JWT ; on garde les deux jetons dans localStorage pour survivre au rechargement de la page
const CLE_ACCESS = 'access';
const CLE_REFRESH = 'refresh';

export const jetons = {
	access: () => localStorage.getItem(CLE_ACCESS),
	enregistrer(access: string, refresh?: string) {
		localStorage.setItem(CLE_ACCESS, access);
		if (refresh) localStorage.setItem(CLE_REFRESH, refresh);
	},
	effacer() {
		localStorage.removeItem(CLE_ACCESS);
		localStorage.removeItem(CLE_REFRESH);
	}
};

// erreur portant le code HTTP et le corps de la réponse de l'API
export class ApiError extends Error {
	constructor(
		public status: number,
		public data: unknown
	) {
		super(`Erreur ${status}`);
	}
}

// utilise le refresh token pour obtenir un nouvel access token ; renvoie false si impossible
async function rafraichir(): Promise<boolean> {
	const refresh = localStorage.getItem(CLE_REFRESH);
	if (!refresh) return false;
	const rep = await fetch(`${API_URL}/auth/refresh/`, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ refresh })
	});
	if (!rep.ok) return false;
	jetons.enregistrer((await rep.json()).access);
	return true;
}

// appelle l'API avec le jeton ; si l'access a expiré (401), le renouvelle une fois puis réessaie
export async function api<T = any>(chemin: string, options: RequestInit = {}, retry = true): Promise<T> {
	const rep = await fetch(`${API_URL}${chemin}`, {
		...options,
		headers: {
			'Content-Type': 'application/json',
			...(jetons.access() ? { Authorization: `Bearer ${jetons.access()}` } : {}),
			...options.headers
		}
	});
	if (rep.status === 401 && retry && (await rafraichir())) return api<T>(chemin, options, false);
	const data = rep.status === 204 ? null : await rep.json().catch(() => null);
	if (!rep.ok) throw new ApiError(rep.status, data);
	return data as T;
}

// transforme une erreur de l'API (champ: [messages]) en une phrase lisible
export function messageErreur(e: unknown): string {
	if (!(e instanceof ApiError)) return 'Impossible de joindre le serveur.';
	const d = e.data as Record<string, unknown> | null;
	if (!d) return `Erreur ${e.status}`;
	if (typeof d.detail === 'string') return d.detail;
	return Object.entries(d)
		.map(([champ, m]) => `${champ} : ${Array.isArray(m) ? m.join(' ') : m}`)
		.join(' — ');
}
