import { describe, expect, test } from 'bun:test';
import type { Hono } from 'hono';
import { createApp } from '../src/app';
import { createTestDb, promoteToStaff } from './helpers/bun-sql';

interface ApiResponse {
	status: number;
	body: any;
}

function makeClient(app: Hono) {
	return async function call(
		method: string,
		path: string,
		body?: unknown,
		token?: string
	): Promise<ApiResponse> {
		const headers: Record<string, string> = {};
		if (body !== undefined) {
			headers['content-type'] = 'application/json';
		}
		if (token) {
			headers.authorization = `Bearer ${token}`;
		}
		const response = await app.request(path, {
			method,
			headers,
			body: body === undefined ? undefined : JSON.stringify(body)
		});
		let parsed: any = null;
		if (response.status !== 204) {
			try {
				parsed = await response.json();
			} catch {
				parsed = null;
			}
		}
		return { status: response.status, body: parsed };
	};
}

function setup() {
	const { db, store } = createTestDb();
	let currentNow = new Date('2026-11-20T00:00:00Z');
	const app = createApp(store, {
		now: () => currentNow,
		sessionTtlHours: 24 * 40
	});
	const call = makeClient(app);
	return {
		db,
		app,
		call,
		setNow: (iso: string) => {
			currentNow = new Date(iso);
		}
	};
}

async function registerCustomer(call: ReturnType<typeof makeClient>, email: string, name: string) {
	const result = await call('POST', '/api/auth/register', {
		name,
		email,
		password: 'password123'
	});
	expect(result.status).toBe(201);
	return { token: result.body.token as string, user: result.body.user };
}

async function createStaffAccount(
	context: ReturnType<typeof setup>,
	email: string,
	name: string,
	serviceIds: string[] = []
) {
	const { token, user } = await registerCustomer(context.call, email, name);
	const staffId = promoteToStaff(context.db, user.id, name, serviceIds);
	return { token, user, staffId };
}

async function createService(
	call: ReturnType<typeof makeClient>,
	token: string,
	name = 'Haircut',
	durationMinutes = 45,
	priceCents = 35000
) {
	const result = await call('POST', '/api/services', { name, durationMinutes, priceCents }, token);
	expect(result.status).toBe(201);
	return result.body.service;
}

describe('health and authentication', () => {
	test('health is public', async () => {
		const { call } = setup();
		const response = await call('GET', '/api/health');
		expect(response.status).toBe(200);
		expect(response.body).toEqual({ status: 'ok' });
	});

	test('register, duplicate email, login, me, and logout', async () => {
		const { call, app } = setup();
		const bad = await call('POST', '/api/auth/register', {
			name: 'Ana',
			email: 'not-an-email',
			password: 'password123'
		});
		expect(bad.status).toBe(400);
		expect(bad.body.code).toBe('VALIDATION_ERROR');

		const { token, user } = await registerCustomer(call, 'Ana@Example.test', 'Ana Cruz');
		expect(user).toEqual({
			id: user.id,
			name: 'Ana Cruz',
			email: 'ana@example.test',
			role: 'customer'
		});

		const duplicate = await call('POST', '/api/auth/register', {
			name: 'Ana 2',
			email: 'ana@example.test',
			password: 'password123'
		});
		expect(duplicate.status).toBe(409);
		expect(duplicate.body.code).toBe('CONFLICT');

		const wrong = await call('POST', '/api/auth/login', {
			email: 'ana@example.test',
			password: 'wrong-password'
		});
		expect(wrong.status).toBe(401);
		expect(wrong.body.code).toBe('UNAUTHENTICATED');

		const login = await call('POST', '/api/auth/login', {
			email: 'ana@example.test',
			password: 'password123'
		});
		expect(login.status).toBe(200);
		expect(login.body.user.email).toBe('ana@example.test');

		const me = await call('GET', '/api/me', undefined, login.body.token);
		expect(me.status).toBe(200);
		expect(me.body.user.name).toBe('Ana Cruz');

		const logout = await call('POST', '/api/auth/logout', undefined, login.body.token);
		expect(logout.status).toBe(204);
		const afterLogout = await call('GET', '/api/me', undefined, login.body.token);
		expect(afterLogout.status).toBe(401);
		expect(token).toBeTruthy();
		expect(app).toBeTruthy();
	});

	test('missing or invalid token is rejected', async () => {
		const { call } = setup();
		expect((await call('GET', '/api/me')).status).toBe(401);
		expect((await call('GET', '/api/me', undefined, 'not-a-real-token')).status).toBe(401);
	});

	test('expired sessions are rejected', async () => {
		const context = setup();
		const { token } = await registerCustomer(context.call, 'expired@example.test', 'Expired');
		context.setNow('2027-02-01T00:00:00Z');
		expect((await context.call('GET', '/api/me', undefined, token)).status).toBe(401);
	});
});

describe('service management and staff profile', () => {
	test('customers cannot manage services; staff can create, patch, and list', async () => {
		const context = setup();
		const { call } = context;
		const customer = await registerCustomer(call, 'customer@example.test', 'Customer');
		const forbidden = await call(
			'POST',
			'/api/services',
			{ name: 'Haircut', durationMinutes: 45 },
			customer.token
		);
		expect(forbidden.status).toBe(403);
		expect(forbidden.body.code).toBe('FORBIDDEN');

		const staff = await createStaffAccount(context, 'staff@example.test', 'Mika');
		const invalid = await call(
			'POST',
			'/api/services',
			{ name: 'Haircut', durationMinutes: 5 },
			staff.token
		);
		expect(invalid.status).toBe(400);

		const haircut = await createService(call, staff.token, 'Haircut', 45, 35000);
		expect(haircut).toMatchObject({
			name: 'Haircut',
			durationMinutes: 45,
			priceCents: 35000,
			active: true
		});

		const patched = await call(
			'PATCH',
			`/api/services/${haircut.id}`,
			{ active: false, priceCents: 40000 },
			staff.token
		);
		expect(patched.status).toBe(200);
		expect(patched.body.service.active).toBe(false);
		expect(patched.body.service.priceCents).toBe(40000);

		const publicList = await call('GET', '/api/services');
		expect(publicList.body.services).toHaveLength(0);

		const staffList = await call('GET', '/api/services?all=1', undefined, staff.token);
		expect(staffList.status).toBe(200);
		expect(staffList.body.services).toHaveLength(1);

		const customerAll = await call('GET', '/api/services?all=1', undefined, customer.token);
		expect(customerAll.status).toBe(403);

		const missing = await call('PATCH', '/api/services/unknown', { active: true }, staff.token);
		expect(missing.status).toBe(404);
	});

	test('staff profile and service assignment', async () => {
		const context = setup();
		const { call } = context;
		const staff = await createStaffAccount(context, 'staff@example.test', 'Mika');
		const haircut = await createService(call, staff.token, 'Haircut', 45);
		const color = await createService(call, staff.token, 'Hair Color', 120);

		const put = await call(
			'PUT',
			'/api/staff/me/services',
			{ serviceIds: [haircut.id, color.id] },
			staff.token
		);
		expect(put.status).toBe(200);
		expect([...put.body.staff.serviceIds].sort()).toEqual([haircut.id, color.id].sort());

		const me = await call('GET', '/api/staff/me', undefined, staff.token);
		expect(me.status).toBe(200);
		expect(me.body.staff.id).toBe(staff.staffId);

		const list = await call('GET', '/api/staff');
		expect(list.status).toBe(200);
		expect([...list.body.staff[0].serviceIds].sort()).toEqual([haircut.id, color.id].sort());

		const unknown = await call(
			'PUT',
			'/api/staff/me/services',
			{ serviceIds: ['missing-service'] },
			staff.token
		);
		expect(unknown.status).toBe(400);

		const customer = await registerCustomer(call, 'customer@example.test', 'Customer');
		expect((await call('GET', '/api/staff/me', undefined, customer.token)).status).toBe(403);
	});
});

describe('availability and booking workflow', () => {
	test('availability returns free slots and excludes busy ranges', async () => {
		const context = setup();
		const { call } = context;
		const staff = await createStaffAccount(context, 'staff@example.test', 'Mika');
		const service = await createService(call, staff.token, 'Consultation', 60);
		await call('PUT', '/api/staff/me/services', { serviceIds: [service.id] }, staff.token);

		const before = await call(
			'GET',
			`/api/availability?serviceId=${service.id}&staffId=${staff.staffId}&date=2026-12-01`
		);
		expect(before.status).toBe(200);
		expect(before.body.slots[0]).toBe('2026-12-01T09:00:00Z');
		expect(before.body.slots).toContain('2026-12-01T16:00:00Z');
		expect(before.body.slots).not.toContain('2026-12-01T16:30:00Z');
		expect(before.body.slots).toHaveLength(15);

		const customer = await registerCustomer(call, 'customer@example.test', 'Customer');
		const booking = await call(
			'POST',
			'/api/bookings',
			{
				serviceId: service.id,
				staffId: staff.staffId,
				startsAt: '2026-12-01T10:00:00Z',
				notes: 'First visit'
			},
			customer.token
		);
		expect(booking.status).toBe(201);

		const after = await call(
			'GET',
			`/api/availability?serviceId=${service.id}&staffId=${staff.staffId}&date=2026-12-01`
		);
		expect(after.body.slots).toContain('2026-12-01T09:00:00Z');
		expect(after.body.slots).not.toContain('2026-12-01T09:30:00Z');
		expect(after.body.slots).not.toContain('2026-12-01T10:00:00Z');
		expect(after.body.slots).not.toContain('2026-12-01T10:30:00Z');
		expect(after.body.slots).toContain('2026-12-01T11:00:00Z');

		expect(
			(
				await call(
					'GET',
					`/api/availability?serviceId=${service.id}&staffId=${staff.staffId}&date=bad-date`
				)
			).status
		).toBe(400);
	});

	test('create, conflict, permissions, confirm, decline, cancel, and history', async () => {
		const context = setup();
		const { call } = context;
		const staff = await createStaffAccount(context, 'staff@example.test', 'Mika');
		const service = await createService(call, staff.token, 'Haircut', 45);
		await call('PUT', '/api/staff/me/services', { serviceIds: [service.id] }, staff.token);

		const ana = await registerCustomer(call, 'ana@example.test', 'Ana');
		const ben = await registerCustomer(call, 'ben@example.test', 'Ben');

		const created = await call(
			'POST',
			'/api/bookings',
			{
				serviceId: service.id,
				staffId: staff.staffId,
				startsAt: '2026-12-01T10:00:00Z',
				notes: 'Window seat'
			},
			ana.token
		);
		expect(created.status).toBe(201);
		expect(created.body.booking).toMatchObject({
			customerId: ana.user.id,
			staffId: staff.staffId,
			serviceId: service.id,
			startsAt: '2026-12-01T10:00:00Z',
			endsAt: '2026-12-01T10:45:00Z',
			status: 'pending',
			notes: 'Window seat'
		});
		const bookingId = created.body.booking.id;

		const overlap = await call(
			'POST',
			'/api/bookings',
			{
				serviceId: service.id,
				staffId: staff.staffId,
				startsAt: '2026-12-01T10:30:00Z'
			},
			ben.token
		);
		expect(overlap.status).toBe(409);
		expect(overlap.body.code).toBe('CONFLICT');

		const backToBack = await call(
			'POST',
			'/api/bookings',
			{
				serviceId: service.id,
				staffId: staff.staffId,
				startsAt: '2026-12-01T11:00:00Z'
			},
			ben.token
		);
		expect(backToBack.status).toBe(201);

		const staffBooking = await call(
			'POST',
			'/api/bookings',
			{ serviceId: service.id, staffId: staff.staffId, startsAt: '2026-12-01T13:00:00Z' },
			staff.token
		);
		expect(staffBooking.status).toBe(403);

		// Ben cannot read or change Ana's booking.
		expect((await call('GET', `/api/bookings/${bookingId}`, undefined, ben.token)).status).toBe(
			403
		);
		expect((await call('GET', '/api/bookings', undefined, ben.token)).body.bookings).toHaveLength(
			1
		);
		expect((await call('GET', '/api/bookings', undefined, staff.token)).body.bookings).toHaveLength(
			2
		);

		const customerConfirm = await call(
			'PATCH',
			`/api/bookings/${bookingId}/status`,
			{ status: 'confirmed' },
			ana.token
		);
		expect(customerConfirm.status).toBe(403);

		const confirmed = await call(
			'PATCH',
			`/api/bookings/${bookingId}/status`,
			{ status: 'confirmed' },
			staff.token
		);
		expect(confirmed.status).toBe(200);
		expect(confirmed.body.booking.status).toBe('confirmed');
		expect(confirmed.body.booking.updatedAt).toBe('2026-11-20T00:00:00Z');

		const again = await call(
			'PATCH',
			`/api/bookings/${bookingId}/status`,
			{ status: 'declined' },
			staff.token
		);
		expect(again.status).toBe(409);

		// Within 24 hours, cancellation is rejected.
		context.setNow('2026-11-30T12:00:00Z');
		const lateCancel = await call(
			'PATCH',
			`/api/bookings/${bookingId}/status`,
			{ status: 'cancelled' },
			ana.token
		);
		expect(lateCancel.status).toBe(400);
		expect(lateCancel.body.code).toBe('VALIDATION_ERROR');

		// More than 24 hours before start, the owner can cancel.
		context.setNow('2026-11-29T09:00:00Z');
		const cancelled = await call(
			'PATCH',
			`/api/bookings/${bookingId}/status`,
			{ status: 'cancelled' },
			ana.token
		);
		expect(cancelled.status).toBe(200);
		expect(cancelled.body.booking.status).toBe('cancelled');

		// Staff can decline Ben's pending booking.
		const benBookingId = backToBack.body.booking.id;
		const declined = await call(
			'PATCH',
			`/api/bookings/${benBookingId}/status`,
			{ status: 'declined' },
			staff.token
		);
		expect(declined.status).toBe(200);
		expect(declined.body.booking.status).toBe('declined');

		// History still contains all records.
		expect((await call('GET', '/api/bookings', undefined, ana.token)).body.bookings).toHaveLength(
			1
		);
		expect((await call('GET', `/api/bookings/${bookingId}`, undefined, staff.token)).status).toBe(
			200
		);
	});

	test('booking validation covers time, alignment, service, staff, and notes', async () => {
		const context = setup();
		const { call } = context;
		const staff = await createStaffAccount(context, 'staff@example.test', 'Mika');
		const otherStaff = await createStaffAccount(context, 'other@example.test', 'Lena');
		const service = await createService(call, staff.token, 'Haircut', 45);
		await call('PUT', '/api/staff/me/services', { serviceIds: [service.id] }, staff.token);
		const customer = await registerCustomer(call, 'customer@example.test', 'Customer');

		const cases: Array<{ label: string; body: Record<string, unknown>; status: number }> = [
			{
				label: 'past time',
				body: {
					serviceId: service.id,
					staffId: staff.staffId,
					startsAt: '2026-11-19T10:00:00Z'
				},
				status: 400
			},
			{
				label: 'outside hours',
				body: {
					serviceId: service.id,
					staffId: staff.staffId,
					startsAt: '2026-12-01T08:00:00Z'
				},
				status: 400
			},
			{
				label: 'misaligned minutes',
				body: {
					serviceId: service.id,
					staffId: staff.staffId,
					startsAt: '2026-12-01T10:15:00Z'
				},
				status: 400
			},
			{
				label: 'unknown service',
				body: {
					serviceId: 'missing',
					staffId: staff.staffId,
					startsAt: '2026-12-01T10:00:00Z'
				},
				status: 404
			},
			{
				label: 'staff does not provide service',
				body: {
					serviceId: service.id,
					staffId: otherStaff.staffId,
					startsAt: '2026-12-01T10:00:00Z'
				},
				status: 404
			},
			{
				label: 'notes too long',
				body: {
					serviceId: service.id,
					staffId: staff.staffId,
					startsAt: '2026-12-01T10:00:00Z',
					notes: 'x'.repeat(501)
				},
				status: 400
			}
		];

		for (const item of cases) {
			const response = await call('POST', '/api/bookings', item.body, customer.token);
			expect(response.status).toBe(item.status);
		}

		expect((await call('GET', '/api/availability')).status).toBe(400);
		expect(
			(
				await call(
					'GET',
					`/api/availability?serviceId=${service.id}&staffId=missing&date=2026-12-01`
				)
			).status
		).toBe(404);
	});

	test('concurrent booking requests cannot double-book a slot', async () => {
		const context = setup();
		const staff = await createStaffAccount(context, 'staff@example.test', 'Mika');
		const service = await createService(context.call, staff.token, 'Consultation', 60);
		await context.call('PUT', '/api/staff/me/services', { serviceIds: [service.id] }, staff.token);
		const customer = await registerCustomer(context.call, 'customer@example.test', 'Customer');
		const body = {
			serviceId: service.id,
			staffId: staff.staffId,
			startsAt: '2026-12-01T10:00:00Z'
		};
		const attempts = await Promise.all(
			Array.from({ length: 8 }, () => context.call('POST', '/api/bookings', body, customer.token))
		);
		expect(attempts.filter((item) => item.status === 201)).toHaveLength(1);
		expect(attempts.filter((item) => item.status === 409)).toHaveLength(7);
	});
});
