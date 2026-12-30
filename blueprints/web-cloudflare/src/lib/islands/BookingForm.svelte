<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, createBooking, getAvailability, listServices, listStaff } from '../api';
	import { loadSession, type StoredSession } from '../session';
	import type { Service, Staff } from '../types';
	import { formatCents, formatDateTime } from '../validate';
	import { withViewTransition } from '../view-transition';

	let session = $state<StoredSession | null>(null);
	let services = $state<Service[]>([]);
	let staff = $state<Staff[]>([]);
	let serviceId = $state('');
	let staffId = $state('');
	let date = $state(new Date().toISOString().slice(0, 10));
	let slots = $state<string[]>([]);
	let startsAt = $state('');
	let notes = $state('');
	let loading = $state(true);
	let loadingSlots = $state(false);
	let submitting = $state(false);
	let error = $state('');
	let message = $state('');

	let qualifiedStaff = $derived(staff.filter((member) => member.serviceIds.includes(serviceId)));

	onMount(async () => {
		session = loadSession();
		try {
			const [serviceResult, staffResult] = await Promise.all([listServices(), listStaff()]);
			services = serviceResult.services;
			staff = staffResult.staff;
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not load booking options.';
		} finally {
			loading = false;
		}
	});

	async function refreshSlots() {
		startsAt = '';
		slots = [];
		if (!serviceId || !staffId || !date) {
			return;
		}
		loadingSlots = true;
		error = '';
		try {
			const result = await getAvailability({ serviceId, staffId, date });
			withViewTransition(() => {
				slots = result.slots;
			});
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not load availability.';
		} finally {
			loadingSlots = false;
		}
	}

	function onServiceChange() {
		if (!qualifiedStaff.some((member) => member.id === staffId)) {
			staffId = '';
		}
		void refreshSlots();
	}

	async function submit() {
		error = '';
		message = '';
		if (!session) {
			error = 'Log in to book an appointment.';
			return;
		}
		if (!serviceId || !staffId || !startsAt) {
			error = 'Choose a service, a staff member, and a free time slot.';
			return;
		}
		submitting = true;
		try {
			await createBooking(session.token, { serviceId, staffId, startsAt, notes });
			message = 'Booking requested. Staff will confirm it.';
			startsAt = '';
			notes = '';
			await refreshSlots();
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not create the booking.';
		} finally {
			submitting = false;
		}
	}
</script>

{#if !session}
	<p class="flash">
		<a href="/login.html">Log in</a> or <a href="/register.html">create an account</a> to book an appointment.
	</p>
{:else if loading}
	<p>Loading booking options...</p>
{:else}
	<form
		onsubmit={(event) => {
			event.preventDefault();
			void submit();
		}}
	>
		<label>
			Service
			<select bind:value={serviceId} onchange={onServiceChange} required>
				<option value="">Choose a service</option>
				{#each services as service (service.id)}
					<option value={service.id}>
						{service.name} ({service.durationMinutes} min, PHP {formatCents(service.priceCents)})
					</option>
				{/each}
			</select>
		</label>
		<label>
			Staff member
			<select bind:value={staffId} onchange={refreshSlots} disabled={!serviceId} required>
				<option value="">Choose a staff member</option>
				{#each qualifiedStaff as member (member.id)}
					<option value={member.id}>{member.name}</option>
				{/each}
			</select>
		</label>
		<label>
			Date (UTC)
			<input type="date" bind:value={date} onchange={refreshSlots} required />
		</label>
		<fieldset>
			<legend>Available time slots</legend>
			{#if loadingSlots}
				<p>Loading slots...</p>
			{:else if !serviceId || !staffId}
				<p class="muted">Choose a service and staff member to see free slots.</p>
			{:else if slots.length === 0}
				<p class="muted">No free slots for this date.</p>
			{:else}
				<div class="slots">
					{#each slots as slot (slot)}
						<button
							type="button"
							class={{ selected: startsAt === slot }}
							aria-pressed={startsAt === slot}
							onclick={() => {
								withViewTransition(() => {
									startsAt = slot;
								});
							}}
						>
							{formatDateTime(slot)}
						</button>
					{/each}
				</div>
			{/if}
		</fieldset>
		<label>
			Notes (optional)
			<textarea bind:value={notes} maxlength="500" rows="3"></textarea>
		</label>
		{#if error}
			<p class="error" role="alert">{error}</p>
		{/if}
		{#if message}
			<p class="flash" role="status">
				{message} <a href="/bookings.html">View my bookings</a>
			</p>
		{/if}
		<button type="submit" disabled={submitting || !startsAt}>
			{submitting ? 'Booking...' : 'Request booking'}
		</button>
	</form>
{/if}
