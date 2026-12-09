<script lang="ts">
	import { connexion } from '#lib/auth.svelte.ts';
	import { messageErreur, ApiError } from '#lib/api.ts';

	let email = $state('');
	let password = $state('');
	let erreur = $state('');
	let envoi = $state(false);

	async function soumettre(e: SubmitEvent) {
		e.preventDefault();
		erreur = '';
		envoi = true;
		try {
			// la redirection vers l'accueil est faite par le layout dès que session.user est rempli
			await connexion(email, password);
		} catch (err) {
			erreur = err instanceof ApiError && err.status === 401 ? 'Email ou mot de passe incorrect.' : messageErreur(err);
		} finally {
			envoi = false;
		}
	}
</script>

<div class="flex min-h-screen items-center justify-center bg-slate-50 p-4">
	<form onsubmit={soumettre} class="w-full max-w-sm space-y-4 rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
		<h1 class="text-xl font-bold">🏭 Connexion</h1>
		{#if erreur}<p class="rounded bg-red-50 p-2 text-sm text-red-700">{erreur}</p>{/if}
		<label class="block text-sm">Email
			<input type="email" bind:value={email} required autocomplete="username" class="mt-1 w-full rounded border border-slate-300 px-3 py-2" />
		</label>
		<label class="block text-sm">Mot de passe
			<input type="password" bind:value={password} required autocomplete="current-password" class="mt-1 w-full rounded border border-slate-300 px-3 py-2" />
		</label>
		<button disabled={envoi} class="w-full rounded bg-slate-900 py-2 text-white hover:bg-slate-700 disabled:opacity-50">
			{envoi ? 'Connexion…' : 'Se connecter'}
		</button>
	</form>
</div>
