<script lang="ts">
	import { onMount } from 'svelte';
	import {
		ApiError,
		createService,
		listBookings,
		listServices,
		listStaff,
		myStaffProfile,
		setMyServices,
		updateBookingStatus,
		updateService
	} from '../api';
	import { loadSession, type StoredSession } from '../session';
	import type { Booking, Service, Staff } from '../types';
	import { formatCents, formatDateTime } from '../validate';
	import { withViewTransition } from '../view-transition';

	let session = $state<StoredSession | null>(null);
	let bookings = $state<Booking[]>([]);
	let services = $state<Service[]>([]);
	let staff = $state<Staff[]>([]);
	let profile = $state<Staff | null>(null);
	let selectedServiceIds = $state<string[]>([]);
	let loading = $state(true);
	let busyId = $state('');
	let error = $state('');
	let message = $state('');

	let serviceName = $state('');
	let durationMinutes = $state(30);
	let priceCents = $state(0);

	let pending = $derived(bookings.filter((booking) => booking.status === 'pending'));

	function displayService(id: string): string {
		return services.find((service) => service.id === id)?.name ?? 'Service';
	}

	function displayStaff(id: string): string {
		return staff.find((member) => member.id === id)?.name ?? 'Staff';
	}

	onMount(async () => {
		session = loadSession();
		if (!session || session.user.role !== 'staff') {
			loading = false;
			return;
		}
		try {
			const [serviceResult, staffResult, bookingResult, profileResult] = await Promise.all([
				listServices(session.token, true),
				listStaff(),
				listBookings(session.token),
				myStaffProfile(session.token)
			]);
			services = serviceResult.services;
			staff = staffResult.staff;
			bookings = bookingResult.bookings;
			profile = profileResult.staff;
			selectedServiceIds = [...profileResult.staff.serviceIds];
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not load the staff dashboard.';
		} finally {
			loading = false;
		}
	});

	async function changeStatus(booking: Booking, status: 'confirmed' | 'declined') {
		if (!session) {
			return;
		}
		error = '';
		message = '';
		busyId = booking.id;
		try {
			const result = await updateBookingStatus(session.token, booking.id, status);
			withViewTransition(() => {
				bookings = bookings.map((item) => (item.id === booking.id ? result.booking : item));
			});
			message = status === 'confirmed' ? 'Booking confirmed.' : 'Booking declined.';
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not update the booking.';
		} finally {
			busyId = '';
		}
	}

	async function addService() {
		if (!session) {
			return;
		}
		error = '';
		message = '';
		try {
			const result = await createService(session.token, {
				name: serviceName.trim(),
				durationMinutes: Number(durationMinutes),
				priceCents: Number(priceCents)
			});
			withViewTransition(() => {
				services = [...services, result.service];
			});
			serviceName = '';
			durationMinutes = 30;
			priceCents = 0;
			message = 'Service created.';
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not create the service.';
		}
	}

	async function toggleActive(service: Service) {
		if (!session) {
			return;
		}
		error = '';
		message = '';
		try {
			const result = await updateService(session.token, service.id, { active: !service.active });
			withViewTransition(() => {
				services = services.map((item) => (item.id === service.id ? result.service : item));
			});
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not update the service.';
		}
	}

	async function saveProfileServices() {
		if (!session) {
			return;
		}
		error = '';
		message = '';
		try {
			const result = await setMyServices(session.token, selectedServiceIds);
			withViewTransition(() => {
				profile = result.staff;
				selectedServiceIds = [...result.staff.serviceIds];
				staff = staff.map((member) => (member.id === result.staff.id ? result.staff : member));
			});
			message = 'Your services were saved.';
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not save your services.';
		}
	}
</script>

{#if !session || session.user.role !== 'staff'}
	<p class="flash">
		Staff access is required. <a href="/login.html">Log in</a> with a staff account.
	</p>
{:else if loading}
	<p>Loading staff dashboard...</p>
{:else}
	{#if error}
		<p class="error" role="alert">{error}</p>
	{/if}
	{#if message}
		<p class="flash" role="status">{message}</p>
	{/if}

	<section aria-labelledby="pending-heading">
		<h2 id="pending-heading">Pending bookings</h2>
		{#if pending.length === 0}
			<p class="muted">No pending bookings.</p>
		{:else}
			<ul class="cards">
				{#each pending as booking (booking.id)}
					<li class="card">
						<h3>{displayService(booking.serviceId)}</h3>
						<p class="muted">With {displayStaff(booking.staffId)}</p>
						<p>{formatDateTime(booking.startsAt)} to {formatDateTime(booking.endsAt)}</p>
						{#if booking.notes}
							<p class="muted">Notes: {booking.notes}</p>
						{/if}
						<div class="actions">
							<button
								type="button"
								disabled={busyId === booking.id}
								onclick={() => void changeStatus(booking, 'confirmed')}
							>
								Confirm
							</button>
							<button
								type="button"
								class="secondary"
								disabled={busyId === booking.id}
								onclick={() => void changeStatus(booking, 'declined')}
							>
								Decline
							</button>
						</div>
					</li>
				{/each}
			</ul>
		{/if}
	</section>

	<section aria-labelledby="profile-heading">
		<h2 id="profile-heading">My services</h2>
		<p class="muted">Select the services {profile?.name ?? 'you'} provides.</p>
		<form
			onsubmit={(event) => {
				event.preventDefault();
				void saveProfileServices();
			}}
		>
			<fieldset class="plain-list">
				<legend>Services</legend>
				{#each services.filter((service) => service.active) as service (service.id)}
					<label class="actions">
						<input type="checkbox" value={service.id} bind:group={selectedServiceIds} />
						{service.name}
					</label>
				{/each}
			</fieldset>
			<button type="submit">Save my services</button>
		</form>
	</section>

	<section aria-labelledby="manage-heading">
		<h2 id="manage-heading">Manage services</h2>
		<ul class="plain-list">
			{#each services as service (service.id)}
				<li class="actions">
					<span
						>{service.name} ({service.durationMinutes} min, PHP {formatCents(
							service.priceCents
						)})</span
					>
					<span class="status">{service.active ? 'active' : 'inactive'}</span>
					<button type="button" class="secondary" onclick={() => void toggleActive(service)}>
						{service.active ? 'Deactivate' : 'Activate'}
					</button>
				</li>
			{/each}
		</ul>
		<form
			onsubmit={(event) => {
				event.preventDefault();
				void addService();
			}}
		>
			<h3>Add a service</h3>
			<label>
				Name
				<input bind:value={serviceName} maxlength="100" required />
			</label>
			<label>
				Duration (minutes)
				<input type="number" bind:value={durationMinutes} min="15" max="480" required />
			</label>
			<label>
				Price (cents)
				<input type="number" bind:value={priceCents} min="0" step="50" required />
			</label>
			<button type="submit">Add service</button>
		</form>
	</section>
{/if}
