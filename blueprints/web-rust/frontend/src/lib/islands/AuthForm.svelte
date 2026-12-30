<script lang="ts">
	import { ApiError, login, register } from '../api';
	import { saveSession } from '../session';
	import { emailLooksValid, registrationError } from '../validate';

	let { mode }: { mode: 'login' | 'register' } = $props();

	let name = $state('');
	let email = $state('');
	let password = $state('');
	let error = $state('');
	let busy = $state(false);
	let isRegister = $derived(mode === 'register');

	async function submit() {
		error = '';
		if (isRegister) {
			const message = registrationError({ name, email, password });
			if (message) {
				error = message;
				return;
			}
		} else if (!emailLooksValid(email) || password.length === 0) {
			error = 'Enter your email and password.';
			return;
		}
		busy = true;
		try {
			const result = isRegister
				? await register({ name: name.trim(), email: email.trim(), password })
				: await login({ email: email.trim(), password });
			saveSession({ token: result.token, user: result.user });
			window.location.assign(result.user.role === 'staff' ? '/staff.html' : '/bookings.html');
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not complete the request.';
		} finally {
			busy = false;
		}
	}
</script>

<form
	onsubmit={(event) => {
		event.preventDefault();
		void submit();
	}}
>
	{#if isRegister}
		<label>
			Name
			<input autocomplete="name" bind:value={name} maxlength="100" required />
		</label>
	{/if}
	<label>
		Email
		<input type="email" autocomplete="email" bind:value={email} maxlength="254" required />
	</label>
	<label>
		Password
		<input
			type="password"
			autocomplete={isRegister ? 'new-password' : 'current-password'}
			bind:value={password}
			minlength={isRegister ? 8 : undefined}
			maxlength="200"
			required
		/>
	</label>
	{#if error}
		<p class="error" role="alert">{error}</p>
	{/if}
	<button type="submit" disabled={busy}>
		{busy ? 'Please wait...' : isRegister ? 'Create account' : 'Log in'}
	</button>
	<p class="muted">
		{#if isRegister}
			Already have an account? <a href="/login.html">Log in</a>.
		{:else}
			New customer? <a href="/register.html">Create an account</a>.
		{/if}
	</p>
</form>
