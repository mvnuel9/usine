<script lang="ts">
	import { goto } from '$app/navigation';
	import { api, ApiError, messageErreur } from '#lib/api.ts';
	import { chargerOptions } from '#lib/relations.ts';
	import { session } from '#lib/auth.svelte.ts';
	import { RESSOURCES, etiquette, peut, type Champ } from '#lib/ressources.ts';

	// id absent = création ; id présent = modification
	let { chemin, id }: { chemin: string; id?: string } = $props();

	const ressource = $derived(RESSOURCES.find((r) => r.chemin === chemin));
	const champs = $derived(
		(ressource?.champs ?? []).filter((c) => !c.seulement || c.seulement === (id ? 'edition' : 'creation'))
	);

	let valeurs = $state<Record<string, any>>({});
	let options = $state<Record<string, { id: any; texte: string }[]>>({});
	let erreurs = $state<Record<string, string>>({});
	let general = $state('');
	let pret = $state(false);
	let envoi = $state(false);

	// date ISO du serveur -> valeur d'un <input type="datetime-local"> (heure locale)
	function versLocal(iso: string): string {
		const d = new Date(iso);
		return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
	}

	// charge les listes de choix des relations puis, en modification, l'objet à éditer
	async function charger() {
		// les choix sont rangés par champ (et non par ressource) car deux champs peuvent viser les comptes avec des rôles différents
		await Promise.all(
			champs.filter((c) => c.relation).map(async (c) => {
				options[c.cle] = await chargerOptions(c.relation!, c.roleRelation);
			})
		);
		const v: Record<string, any> = {};
		for (const c of champs) v[c.cle] = c.type === 'multi' || c.type === 'lignes' ? [] : c.type === 'bool' ? true : '';
		if (id) {
			const o = await api(`/${chemin}/${id}/`);
			for (const c of champs) {
				if (!(c.cle in o)) continue;
				v[c.cle] = c.type === 'datetime' && o[c.cle] ? versLocal(o[c.cle]) : (o[c.cle] ?? '');
			}
		}
		valeurs = v;
		pret = true;
	}

	$effect(() => {
		chemin; id;
		pret = false;
		charger().catch((e) => (general = messageErreur(e)));
	});

	// prépare la valeur envoyée à l'API pour un champ
	function pour(c: Champ): any {
		const v = valeurs[c.cle];
		if (c.type === 'lignes') return v.filter((l: any) => l.piece && l.quantite);
		if (c.type === 'multi' || c.type === 'bool') return v;
		if (v === '' || v === null) return c.type === 'text' || c.type === 'password' || c.type === 'select' ? v : null;
		if (c.type === 'number') return Number(v);
		if (c.type === 'datetime') return new Date(v).toISOString();
		return v;
	}

	async function soumettre(e: SubmitEvent) {
		e.preventDefault();
		erreurs = {};
		general = '';
		envoi = true;
		const corps: Record<string, any> = {};
		for (const c of champs) {
			const v = pour(c);
			// POURQUOI : un champ facultatif laissé vide est omis, l'API utilise alors sa valeur par défaut
			if (!c.requis && (v === '' || v === null)) continue;
			corps[c.cle] = v;
		}
		try {
			await api(id ? `/${chemin}/${id}/` : `/${chemin}/`, { method: id ? 'PATCH' : 'POST', body: JSON.stringify(corps) });
			await goto(`/${chemin}`);
		} catch (err) {
			if (err instanceof ApiError && err.status === 400 && err.data && typeof err.data === 'object') {
				for (const [k, m] of Object.entries(err.data as Record<string, unknown>)) {
					const txt = Array.isArray(m) ? m.map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).join(' ') : String(m);
					// une erreur sur un champ inconnu du formulaire (ex. non_field_errors) va en haut
					if (champs.some((c) => c.cle === k)) erreurs[k] = txt;
					else general += `${txt} `;
				}
			} else general = messageErreur(err);
		} finally {
			envoi = false;
		}
	}

	const entree = 'mt-1 w-full rounded border border-slate-300 px-3 py-2 text-sm';
</script>

{#if !ressource}
	<p class="text-slate-500">Rubrique introuvable.</p>
{:else if !peut(chemin, id ? 'modification' : 'creation', session.user?.role)}
	<p class="rounded bg-amber-50 p-3 text-amber-800">Votre rôle ne permet pas cette action.</p>
{:else}
	<h1 class="mb-4 text-2xl font-bold">{id ? 'Modifier' : 'Nouveau'} · {ressource.titre}</h1>
	{#if general}<p class="mb-3 rounded bg-red-50 p-3 text-sm text-red-700">{general}</p>{/if}
	{#if pret}
		<form onsubmit={soumettre} class="max-w-xl space-y-4 rounded-lg border border-slate-200 bg-white p-6">
			{#each champs as c (c.cle)}
				<div class="text-sm">
					<label class="font-medium" for={c.cle}>{c.titre}{c.requis ? ' *' : ''}</label>
					{#if c.type === 'text' || c.type === 'number' || c.type === 'date' || c.type === 'datetime' || c.type === 'password'}
						<input
							id={c.cle}
							type={c.type === 'datetime' ? 'datetime-local' : c.type}
							bind:value={valeurs[c.cle]}
							required={c.requis}
							min={c.type === 'number' ? 0 : undefined}
							autocomplete={c.type === 'password' ? 'new-password' : 'off'}
							class={entree}
						/>
					{:else if c.type === 'select'}
						<select id={c.cle} bind:value={valeurs[c.cle]} required={c.requis} class={entree}>
							{#if !c.requis}<option value="">—</option>{/if}
							{#each c.choix ?? [] as [val, txt] (val)}<option value={val}>{txt}</option>{/each}
						</select>
					{:else if c.type === 'relation'}
						<select id={c.cle} bind:value={valeurs[c.cle]} required={c.requis} class={entree}>
							<option value="">—</option>
							{#each options[c.cle] ?? [] as o (o.id)}<option value={o.id}>{o.texte}</option>{/each}
						</select>
						{#if !(options[c.cle] ?? []).length}
							<p class="mt-1 text-xs text-amber-600">Aucun choix disponible (liste vide ou accès refusé).</p>
						{/if}
					{:else if c.type === 'multi'}
						<select id={c.cle} multiple size="6" bind:value={valeurs[c.cle]} class={entree}>
							{#each options[c.cle] ?? [] as o (o.id)}<option value={o.id}>{o.texte}</option>{/each}
						</select>
						<p class="mt-1 text-xs text-slate-400">Ctrl/Cmd + clic pour en choisir plusieurs.</p>
					{:else if c.type === 'bool'}
						<input id={c.cle} type="checkbox" bind:checked={valeurs[c.cle]} class="ml-2" />
					{:else if c.type === 'lignes'}
						<div class="mt-1 space-y-2">
							{#each valeurs[c.cle] as l, i (i)}
								<div class="flex gap-2">
									<select bind:value={l.piece} class="flex-1 rounded border border-slate-300 px-2 py-2 text-sm">
										<option value="">Pièce…</option>
										{#each options[c.cle] ?? [] as o (o.id)}<option value={o.id}>{o.texte}</option>{/each}
									</select>
									<input type="number" min="1" placeholder="Qté" bind:value={l.quantite} class="w-24 rounded border border-slate-300 px-2 py-2 text-sm" />
									<button type="button" onclick={() => valeurs[c.cle].splice(i, 1)} class="rounded border px-2">✕</button>
								</div>
							{/each}
							<button type="button" onclick={() => valeurs[c.cle].push({ piece: '', quantite: 1 })} class="rounded border px-3 py-1 text-xs">+ Ajouter une pièce</button>
						</div>
					{/if}
					{#if erreurs[c.cle]}<p class="mt-1 text-xs text-red-600">{erreurs[c.cle]}</p>{/if}
				</div>
			{/each}
			<div class="flex gap-3 pt-2">
				<button disabled={envoi} class="rounded bg-slate-900 px-4 py-2 text-sm text-white hover:bg-slate-700 disabled:opacity-50">
					{envoi ? 'Enregistrement…' : 'Enregistrer'}
				</button>
				<a href="/{chemin}" class="rounded border border-slate-300 px-4 py-2 text-sm hover:bg-slate-100">Annuler</a>
			</div>
		</form>
	{:else if !general}
		<p class="text-slate-500">Chargement…</p>
	{/if}
{/if}
