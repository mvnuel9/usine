<script lang="ts">
	import './layout.css';
	import favicon from '#lib/assets/favicon.svg';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import { session, chargerSession, deconnexion, LIBELLES_ROLE } from '#lib/auth.svelte.ts';
	import { RESSOURCES } from '#lib/ressources.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const surConnexion = $derived(page.url.pathname === '/connexion');
	// groupes du menu, filtrés selon le rôle de l'utilisateur
	const groupes = $derived(
		Object.entries(
			Object.groupBy(
				RESSOURCES.filter((r) => !r.roles || (session.user && r.roles.includes(session.user.role))),
				(r) => r.groupe
			)
		)
	);

	onMount(chargerSession);

	// redirige vers la connexion si personne n'est connecté, et vers l'accueil si on est déjà connecté
	$effect(() => {
		if (!session.pret) return;
		if (!session.user && !surConnexion) goto('/connexion');
		if (session.user && surConnexion) goto('/');
	});

	function quitter() {
		deconnexion();
		goto('/connexion');
	}
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<title>Usine</title>
</svelte:head>

{#if !session.pret}
	<p class="p-8 text-slate-500">Chargement…</p>
{:else if surConnexion}
	{@render children()}
{:else if session.user}
	<div class="flex min-h-screen bg-slate-50 text-slate-800">
		<aside class="w-60 shrink-0 border-r border-slate-200 bg-white p-4">
			<a href="/" class="mb-6 block text-lg font-bold">🏭 Usine</a>
			<nav class="space-y-4 text-sm">
				{#each groupes as [groupe, items] (groupe)}
					<div>
						<p class="mb-1 text-xs font-semibold uppercase text-slate-400">{groupe}</p>
						{#each items ?? [] as r (r.chemin)}
							<a
								href="/{r.chemin}"
								class="block rounded px-2 py-1 hover:bg-slate-100 {page.params.ressource === r.chemin ? 'bg-slate-100 font-semibold' : ''}"
								>{r.titre}</a
							>
						{/each}
					</div>
				{/each}
			</nav>
		</aside>
		<div class="flex-1">
			<header class="flex items-center justify-end gap-3 border-b border-slate-200 bg-white px-6 py-3 text-sm">
				<span>{session.user.username} · <span class="text-slate-500">{LIBELLES_ROLE[session.user.role]}</span></span>
				<button onclick={quitter} class="rounded border border-slate-300 px-3 py-1 hover:bg-slate-100">Déconnexion</button>
			</header>
			<main class="p-6">{@render children()}</main>
		</div>
	</div>
{/if}
