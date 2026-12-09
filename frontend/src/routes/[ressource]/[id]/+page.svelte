<script lang="ts">
	import { page } from '$app/state';
	import Formulaire from '#lib/Formulaire.svelte';
</script>

<Formulaire chemin={page.params.ressource!} id={page.params.id!} />
