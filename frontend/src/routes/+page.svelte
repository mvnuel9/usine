<script lang="ts">
	import { onMount } from 'svelte';
	import { api } from '#lib/api.ts';
	import { session, LIBELLES_ROLE, type Role } from '#lib/auth.svelte.ts';
	import { chargerOptions } from '#lib/relations.ts';

	type Liste = { count: number; results: Record<string, any>[] };

	// indicateurs : un appel par carte, seul le champ "count" de la réponse paginée est utilisé
	// POURQUOI : page_size=1 évite de télécharger des données dont on n'affiche que le total
	// POURQUOI : chaque carte et chaque bloc indique les rôles pour lesquels il est utile, pour ne montrer que ce qui concerne le métier de la personne
	const TOUS: Role[] = ['admin', 'responsable_atelier', 'responsable_equipe', 'operateur', 'gestionnaire_stock'];
	const PROD: Role[] = ['admin', 'responsable_atelier', 'responsable_equipe', 'operateur'];
	const STOCK: Role[] = ['admin', 'gestionnaire_stock'];
	const CARTES: { titre: string; url: string; lien: string; roles: Role[]; alerte?: boolean }[] = [
		{ titre: 'Ateliers', url: 'ateliers/?', lien: '/ateliers', roles: ['admin', 'responsable_atelier'] },
		{ titre: 'Lignes', url: 'lignes/?', lien: '/lignes', roles: ['admin', 'responsable_atelier'] },
		{ titre: 'Opérateurs', url: 'operateurs/?', lien: '/operateurs', roles: ['admin', 'responsable_equipe'] },
		{ titre: 'Lots de production', url: 'lots/?', lien: '/lots', roles: PROD },
		{ titre: 'Incidents', url: 'incidents/?', lien: '/incidents', roles: PROD },
		{ titre: 'Machines à retirer', url: 'machines/?etat=a_retirer&', lien: '/machines', alerte: true, roles: ['admin', 'responsable_atelier', 'operateur'] },
		{ titre: 'Machines hors service', url: 'machines/?etat=hors_service&', lien: '/machines', alerte: true, roles: ['admin', 'responsable_atelier', 'operateur'] },
		{ titre: 'Pièces', url: 'pieces/?', lien: '/pieces', roles: STOCK },
		{ titre: 'Pièces en rupture', url: 'pieces/?rupture=true&', lien: '/pieces', alerte: true, roles: STOCK },
		{ titre: 'Fournisseurs', url: 'fournisseurs/?', lien: '/fournisseurs', roles: STOCK },
		{ titre: 'Achats', url: 'achats/?', lien: '/achats', roles: STOCK }
	];
	const role = $derived(session.user?.role);
	// cartes affichées pour le rôle courant, avec leur position d'origine pour retrouver leur total
	const visibles = $derived(CARTES.map((c, i) => ({ ...c, i })).filter((c) => role && c.roles.includes(role)));
	const voir = (roles: Role[]) => !!role && roles.includes(role);

	let totaux = $state<(number | null)[]>(CARTES.map(() => null));
	let incidents = $state<Liste | null>(null);
	let ruptures = $state<Liste | null>(null);
	let maintenances = $state<Liste | null>(null);
	let achats = $state<Liste | null>(null);
	let pieces = $state<Record<string, string>>({});
	let fournisseurs = $state<Record<string, string>>({});
	let lots = $state<Record<string, string>>({});
	let types = $state<Record<string, string>>({});
	let machines = $state<Record<string, string>>({});

	const table = (opts: { id: any; texte: string }[]) => Object.fromEntries(opts.map((o) => [String(o.id), o.texte]));

	onMount(() => {
		// POURQUOI : on n'appelle que les données affichées pour ce rôle, et chaque bloc se charge seul : si l'un échoue, les autres s'affichent quand même
		const r = session.user?.role;
		if (!r) return;
		CARTES.forEach((c, i) => {
			if (c.roles.includes(r)) api<Liste>(`/${c.url}page_size=1`).then((d) => (totaux[i] = d.count)).catch(() => {});
		});
		if (PROD.includes(r)) {
			api<Liste>('/incidents/?page_size=5').then((d) => (incidents = d)).catch(() => {});
			chargerOptions('lots').then((o) => (lots = table(o)));
			chargerOptions('types-incident').then((o) => (types = table(o)));
		}
		if (["admin", "responsable_atelier", "operateur"].includes(r)) {
			api<Liste>('/maintenances/?page_size=5').then((d) => (maintenances = d)).catch(() => {});
			chargerOptions('machines').then((o) => (machines = table(o)));
		}
		if (STOCK.includes(r)) {
			api<Liste>('/pieces/?rupture=true&page_size=5').then((d) => (ruptures = d)).catch(() => {});
			api<Liste>('/achats/?page_size=5').then((d) => (achats = d)).catch(() => {});
			chargerOptions('pieces').then((o) => (pieces = table(o)));
			chargerOptions('fournisseurs').then((o) => (fournisseurs = table(o)));
		}
	});

	const date = (iso: string) => new Date(iso).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' });
</script>

<h1 class="text-2xl font-bold">Bonjour {session.user?.username}</h1>
<p class="mt-1 text-sm text-slate-500">{session.user ? LIBELLES_ROLE[session.user.role] : ''}</p>

<div class="mt-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
	{#each visibles as c (c.titre)}
		<a href={c.lien} class="rounded-lg border border-slate-200 bg-white p-4 hover:shadow">
			<p class="text-sm text-slate-500">{c.titre}</p>
			<p class="mt-1 text-3xl font-bold {c.alerte && totaux[c.i] ? 'text-red-600' : ''}">{totaux[c.i] ?? '—'}</p>
		</a>
	{/each}
</div>

<div class="mt-8 grid gap-6 lg:grid-cols-3">
	{#if voir(PROD)}
	<section class="rounded-lg border border-slate-200 bg-white p-4">
		<h2 class="mb-2 font-semibold">Derniers incidents</h2>
		{#each incidents?.results ?? [] as i (i.id)}
			<p class="border-t border-slate-100 py-2 text-sm">
				<span class="font-medium">{types[String(i.type_incident)] ?? `Type ${i.type_incident}`}</span>
				<span class="text-slate-500"> · {lots[String(i.lot)] ?? `Lot ${i.lot}`} · {i.temps_arret} min d'arrêt</span>
			</p>
		{:else}<p class="text-sm text-slate-400">Aucun incident</p>{/each}
	</section>
	{/if}
	{#if voir(STOCK)}
	<section class="rounded-lg border border-slate-200 bg-white p-4">
		<h2 class="mb-2 font-semibold">Pièces en rupture</h2>
		{#each ruptures?.results ?? [] as p (p.id)}
			<p class="border-t border-slate-100 py-2 text-sm">{p.reference} - {p.libelle}</p>
		{:else}<p class="text-sm text-slate-400">Aucune pièce en rupture</p>{/each}
		{#if ruptures && ruptures.count > 5}<a href="/pieces" class="text-xs text-blue-600">Voir les {ruptures.count} pièces</a>{/if}
	</section>
	<section class="rounded-lg border border-slate-200 bg-white p-4">
		<h2 class="mb-2 font-semibold">Derniers achats</h2>
		{#each achats?.results ?? [] as a (a.id)}
			<p class="border-t border-slate-100 py-2 text-sm">
				<span class="font-medium">{pieces[String(a.piece)] ?? `Pièce ${a.piece}`}</span>
				<span class="text-slate-500"> · {fournisseurs[String(a.fournisseur)] ?? `Fournisseur ${a.fournisseur}`} · {a.quantite} × {a.prix_achat} FCFA</span>
			</p>
		{:else}<p class="text-sm text-slate-400">Aucun achat</p>{/each}
	</section>
	{/if}
	{#if voir(["admin", "responsable_atelier", "operateur"])}
	<section class="rounded-lg border border-slate-200 bg-white p-4">
		<h2 class="mb-2 font-semibold">Dernières maintenances</h2>
		{#each maintenances?.results ?? [] as m (m.id)}
			<p class="border-t border-slate-100 py-2 text-sm">
				<span class="font-medium">{machines[String(m.machine)] ?? `Machine ${m.machine}`}</span>
				<span class="text-slate-500"> · {date(m.debut)} · {m.duree} min</span>
			</p>
		{:else}<p class="text-sm text-slate-400">Aucune maintenance</p>{/each}
	</section>
	{/if}
</div>
