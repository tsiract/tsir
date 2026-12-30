<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, listServices } from '../api';
	import type { Service } from '../types';
	import { formatCents } from '../validate';

	let services = $state<Service[]>([]);
	let loading = $state(true);
	let error = $state('');

	onMount(async () => {
		try {
			const result = await listServices();
			services = result.services;
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not load services.';
		} finally {
			loading = false;
		}
	});
</script>

{#if loading}
	<p>Loading services...</p>
{:else if error}
	<p class="error" role="alert">{error}</p>
{:else if services.length === 0}
	<p>No services are available yet.</p>
{:else}
	<ul class="cards">
		{#each services as service (service.id)}
			<li class="card">
				<h2>{service.name}</h2>
				<p class="muted">{service.durationMinutes} minutes</p>
				<p>PHP {formatCents(service.priceCents)}</p>
				<a href="/book.html">Book this service</a>
			</li>
		{/each}
	</ul>
{/if}
