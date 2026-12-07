<script lang="ts">
	import { page } from '$app/state';
	import { api, messageErreur } from '#lib/api.ts';
	import { session } from '#lib/auth.svelte.ts';
	import { chargerOptions } from '#lib/relations.ts';
	import { RESSOURCES, peut } from '#lib/ressources.ts';

	type Liste = { count: number; next: string | null; previous: string | null; results: Record<string, unknown>[] };

	const ressource = $derived(
		RESSOURCES.find((r) => r.chemin === page.params.ressource && (!r.roles || (session.user && r.roles.includes(session.user.role))))
	);
	let numPage = $state(1);
	let donnees = $state<Liste | null>(null);
	// libellés des relations : { chemin de la ressource liée -> { id -> texte } }
	let libelles = $state<Record<string, Record<string, string>>>({});
	let erreur = $state('');
	let erreurAction = $state('');
	// incrémenté après une suppression pour relancer le chargement de la liste
	let version = $state(0);
	const role = $derived(session.user?.role);

	// recharge la liste quand la ressource ou la page change ; revient à la page 1 si la ressource change
	let derniere = '';
	$effect(() => {
		if (!ressource) return;
		if (derniere !== ressource.chemin) {
			derniere = ressource.chemin;
			numPage = 1;
		}
		const chemin = ressource.chemin;
		const p = numPage;
	version;
		donnees = null;
		erreur = '';
		// POURQUOI : on charge les libellés avant d'afficher le tableau, pour ne pas montrer des ids qui changent ensuite en texte
		const rels = [...new Set(ressource.champs.filter((c) => c.relation && ressource.colonnes.some((k) => k.cle === c.cle)).map((c) => c.relation!))];
		Promise.all([api<Liste>(`/${chemin}/?page=${p}`), Promise.all(rels.map((r) => chargerOptions(r)))])
			.then(([d, opts]) => {
				libelles = Object.fromEntries(rels.map((r, i) => [r, Object.fromEntries(opts[i].map((o) => [String(o.id), o.texte]))]));
				donnees = d;
			})
			.catch((e) => (erreur = messageErreur(e)));
	});

	// affiche une valeur de l'API : null → tiret, objet → son libellé si présent
	function afficher(v: unknown, cle: string): string {
		if (v === null || v === undefined || v === '') return '—';
		// si la colonne est une relation, on affiche le libellé de l'objet lié (l'id si on n'a pas pu le charger)
		const champ = ressource?.champs.find((c) => c.cle === cle);
		// POURQUOI : l'API renvoie des dates ISO et des codes d'état ; on les met en forme pour la lecture
		if (champ?.type === 'datetime') return new Date(String(v)).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' });
		if (champ?.type === 'date') return new Date(`${v}T00:00:00`).toLocaleDateString('fr-FR');
		if (champ?.type === 'select') return champ.choix?.find(([val]) => val === v)?.[1] ?? String(v);
		const rel = champ?.relation;
		if (rel && libelles[rel]?.[String(v)]) return libelles[rel][String(v)];
		if (typeof v === 'object') return JSON.stringify(v);
		return String(v);
	}

	async function supprimer(id: unknown) {
		const verbe = ressource?.chemin === 'users' ? 'désactiver ce compte' : 'supprimer cet élément';
		if (!confirm(`Voulez-vous vraiment ${verbe} ?`)) return;
		erreurAction = '';
		try {
			await api(`/${ressource!.chemin}/${id}/`, { method: 'DELETE' });
			// POURQUOI : si on supprime le dernier élément d'une page, on recule d'une page pour ne pas afficher une page vide
			if (donnees?.results.length === 1 && numPage > 1) numPage--;
			version++;
		} catch (e) {
			erreurAction = messageErreur(e);
		}
	}
</script>

{#if !ressource}
	<p class="text-slate-500">Rubrique introuvable.</p>
{:else}
	<div class="mb-4 flex items-center justify-between">
		<h1 class="text-2xl font-bold">{ressource.titre}</h1>
		{#if peut(ressource.chemin, 'creation', role)}
			<a href="/{ressource.chemin}/nouveau" class="rounded bg-slate-900 px-4 py-2 text-sm text-white hover:bg-slate-700">+ Nouveau</a>
		{/if}
	</div>
	{#if erreurAction}<p class="mb-3 rounded bg-red-50 p-3 text-sm text-red-700">{erreurAction}</p>{/if}
	{#if erreur}
		<p class="rounded bg-red-50 p-3 text-red-700">{erreur}</p>
	{:else if !donnees}
		<p class="text-slate-500">Chargement…</p>
	{:else}
		<div class="overflow-x-auto rounded-lg border border-slate-200 bg-white">
			<table class="w-full text-left text-sm">
				<thead class="bg-slate-100 text-xs uppercase text-slate-500">
					<tr>{#each ressource.colonnes as c (c.cle)}<th class="px-4 py-2">{c.titre}</th>{/each}<th class="px-4 py-2"></th></tr>
				</thead>
				<tbody>
					{#each donnees.results as ligne, i (i)}
						<tr class="border-t border-slate-100">
							{#each ressource.colonnes as c (c.cle)}<td class="px-4 py-2">{afficher(ligne[c.cle], c.cle)}</td>{/each}
							<td class="space-x-3 px-4 py-2 text-right">
								{#if peut(ressource.chemin, 'modification', role)}
									<a href="/{ressource.chemin}/{ligne.id}" class="text-blue-600 hover:underline">Modifier</a>
								{/if}
								{#if peut(ressource.chemin, 'suppression', role)}
									<button onclick={() => supprimer(ligne.id)} class="text-red-600 hover:underline">
										{ressource.chemin === 'users' ? 'Désactiver' : 'Supprimer'}
									</button>
								{/if}
							</td>
						</tr>
					{:else}
						<tr><td class="px-4 py-6 text-center text-slate-400" colspan={ressource.colonnes.length + 1}>Aucun élément</td></tr>
					{/each}
				</tbody>
			</table>
		</div>
		<div class="mt-3 flex items-center gap-3 text-sm">
			<button disabled={!donnees.previous} onclick={() => numPage--} class="rounded border px-3 py-1 disabled:opacity-40">Précédent</button>
			<span>Page {numPage} · {donnees.count} élément(s)</span>
			<button disabled={!donnees.next} onclick={() => numPage++} class="rounded border px-3 py-1 disabled:opacity-40">Suivant</button>
		</div>
	{/if}
{/if}
