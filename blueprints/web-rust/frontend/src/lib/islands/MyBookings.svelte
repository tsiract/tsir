<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, listBookings, listServices, listStaff, updateBookingStatus } from '../api';
	import { loadSession, type StoredSession } from '../session';
	import type { Booking, Service, Staff } from '../types';
	import { formatDateTime } from '../validate';
	import { withViewTransition } from '../view-transition';

	let session = $state<StoredSession | null>(null);
	let bookings = $state<Booking[]>([]);
	let services = $state<Service[]>([]);
	let staff = $state<Staff[]>([]);
	let loading = $state(true);
	let busyId = $state('');
	let error = $state('');
	let message = $state('');

	function serviceName(id: string): string {
		return services.find((service) => service.id === id)?.name ?? 'Service';
	}

	function staffName(id: string): string {
		return staff.find((member) => member.id === id)?.name ?? 'Staff';
	}

	async function load(token: string) {
		const [bookingResult, serviceResult, staffResult] = await Promise.all([
			listBookings(token),
			listServices(),
			listStaff()
		]);
		bookings = bookingResult.bookings;
		services = serviceResult.services;
		staff = staffResult.staff;
	}

	onMount(async () => {
		session = loadSession();
		if (!session) {
			loading = false;
			return;
		}
		try {
			await load(session.token);
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not load bookings.';
		} finally {
			loading = false;
		}
	});

	async function cancel(booking: Booking) {
		if (!session) {
			return;
		}
		error = '';
		message = '';
		busyId = booking.id;
		try {
			const result = await updateBookingStatus(session.token, booking.id, 'cancelled');
			withViewTransition(() => {
				bookings = bookings.map((item) => (item.id === booking.id ? result.booking : item));
			});
			message = 'Booking cancelled.';
		} catch (cause) {
			error = cause instanceof ApiError ? cause.message : 'Could not cancel the booking.';
		} finally {
			busyId = '';
		}
	}
</script>

{#if !session}
	<p class="flash">
		<a href="/login.html">Log in</a> to see your bookings.
	</p>
{:else if loading}
	<p>Loading bookings...</p>
{:else if error && bookings.length === 0}
	<p class="error" role="alert">{error}</p>
{:else if bookings.length === 0}
	<p>No bookings yet. <a href="/book.html">Book an appointment</a>.</p>
{:else}
	{#if error}
		<p class="error" role="alert">{error}</p>
	{/if}
	{#if message}
		<p class="flash" role="status">{message}</p>
	{/if}
	<ul class="cards">
		{#each bookings as booking (booking.id)}
			<li class="card">
				<h2>{serviceName(booking.serviceId)}</h2>
				<p class="muted">With {staffName(booking.staffId)}</p>
				<p>{formatDateTime(booking.startsAt)} to {formatDateTime(booking.endsAt)}</p>
				<p>Status: <span class="status">{booking.status}</span></p>
				{#if booking.notes}
					<p class="muted">Notes: {booking.notes}</p>
				{/if}
				{#if booking.status === 'pending' || booking.status === 'confirmed'}
					<div class="actions">
						<button
							type="button"
							class="secondary"
							disabled={busyId === booking.id}
							onclick={() => void cancel(booking)}
						>
							{busyId === booking.id ? 'Cancelling...' : 'Cancel booking'}
						</button>
					</div>
					<p class="muted">You can cancel more than 24 hours before the start time.</p>
				{/if}
			</li>
		{/each}
	</ul>
{/if}
