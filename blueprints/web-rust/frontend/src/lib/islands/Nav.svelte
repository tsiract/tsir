<script lang="ts">
	import { onMount } from 'svelte';
	import { logout } from '../api';
	import { clearSession, loadSession, type StoredSession } from '../session';
	import { withViewTransition } from '../view-transition';

	let session = $state<StoredSession | null>(null);

	onMount(() => {
		session = loadSession();
	});

	async function handleLogout() {
		if (!session) {
			return;
		}
		try {
			await logout(session.token);
		} catch {
			// Local logout still succeeds if the session already expired.
		}
		clearSession();
		session = null;
		withViewTransition(() => {
			window.location.assign('/');
		});
	}
</script>

<header class="site-header">
	<a class="brand" href="/">TSIR Booking</a>
	<nav aria-label="Main">
		<a href="/">Services</a>
		<a href="/book.html">Book</a>
		<a href="/bookings.html">My bookings</a>
		{#if session?.user.role === 'staff'}
			<a href="/staff.html">Staff</a>
		{/if}
		{#if session}
			<span class="who">Hi, {session.user.name}</span>
			<button type="button" class="secondary" onclick={handleLogout}>Log out</button>
		{:else}
			<a href="/login.html">Log in</a>
			<a href="/register.html">Register</a>
		{/if}
	</nav>
</header>
