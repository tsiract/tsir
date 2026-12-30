import { Hono } from 'hono';
import type { Context } from 'hono';
import type { ContentfulStatusCode } from 'hono/utils/http-status';
import {
	canCustomerCancel,
	bookingEndsAt,
	dayBoundsUtc,
	generateSlots,
	isBookableStart,
	isRecord,
	parseBookingInput,
	parseDateOnly,
	parseLoginInput,
	parseRegisterInput,
	parseServiceIds,
	parseServiceInput,
	parseServicePatch,
	parseIsoUtc,
	toIso
} from './domain';
import {
	HttpError,
	conflict,
	forbidden,
	notFound,
	unauthenticated,
	validationError
} from './errors';
import { generateToken, hashPassword, sha256Hex, verifyPassword } from './password';
import type { BookingStore } from './db/ports';
import type { BookingRecord, BookingStatus, ServiceRecord, StaffRecord, UserRecord } from './types';

export interface AppOptions {
	now?: () => Date;
	sessionTtlHours?: number;
	onAssetRequest?: (request: Request) => Promise<Response>;
}

const DEFAULT_SESSION_TTL_HOURS = 168;
const QUERY_PAGE_SIZE = 100;

function currentDate(options: AppOptions): Date {
	return options.now ? options.now() : new Date();
}

function publicUser(user: UserRecord) {
	return { id: user.id, name: user.name, email: user.email, role: user.role };
}

function publicService(service: ServiceRecord) {
	return {
		id: service.id,
		name: service.name,
		durationMinutes: service.durationMinutes,
		priceCents: service.priceCents,
		active: service.active
	};
}

function publicStaff(staff: StaffRecord, serviceIds: string[]) {
	return { id: staff.id, name: staff.name, serviceIds };
}

function publicBooking(booking: BookingRecord) {
	return {
		id: booking.id,
		customerId: booking.customerId,
		serviceId: booking.serviceId,
		staffId: booking.staffId,
		startsAt: booking.startsAt,
		endsAt: booking.endsAt,
		status: booking.status,
		notes: booking.notes,
		createdAt: booking.createdAt,
		updatedAt: booking.updatedAt
	};
}

async function readJson(c: Context): Promise<unknown> {
	try {
		return await c.req.json();
	} catch {
		throw validationError('Request body must be valid JSON');
	}
}

interface AuthContext {
	user: UserRecord;
	tokenHash: string;
}

async function requireAuth(c: Context, store: BookingStore, now: Date): Promise<AuthContext> {
	const header = c.req.header('authorization') ?? '';
	const match = /^Bearer\s+(\S+)$/.exec(header);
	if (!match) {
		throw unauthenticated();
	}
	const tokenHash = await sha256Hex(match[1]);
	const session = await store.findSession(tokenHash);
	if (!session) {
		throw unauthenticated('Session is invalid or expired');
	}
	if (session.expiresAt <= toIso(now)) {
		await store.deleteSession(tokenHash);
		throw unauthenticated('Session is invalid or expired');
	}
	const user = await store.findUserById(session.userId);
	if (!user) {
		throw unauthenticated('Session is invalid or expired');
	}
	return { user, tokenHash };
}

async function requireStaff(c: Context, store: BookingStore, now: Date): Promise<AuthContext> {
	const auth = await requireAuth(c, store, now);
	if (auth.user.role !== 'staff') {
		throw forbidden('Staff access required');
	}
	return auth;
}

async function createSessionForUser(
	store: BookingStore,
	userId: string,
	now: Date,
	options: AppOptions
): Promise<string> {
	const token = generateToken();
	const ttlHours = options.sessionTtlHours ?? DEFAULT_SESSION_TTL_HOURS;
	const expiresAt = toIso(new Date(now.getTime() + ttlHours * 60 * 60 * 1000));
	await store.createSession({ tokenHash: await sha256Hex(token), userId, expiresAt });
	await store.deleteExpiredSessions(toIso(now));
	return token;
}

async function staffWithServices(store: BookingStore, staff: StaffRecord) {
	return publicStaff(staff, await store.getStaffServiceIds(staff.id));
}

export function createApp(store: BookingStore, options: AppOptions = {}): Hono {
	const app = new Hono();

	app.onError((error, c) => {
		if (error instanceof HttpError) {
			return c.json(
				{ error: error.message, code: error.code },
				error.status as ContentfulStatusCode
			);
		}
		console.error('Unhandled error', error);
		return c.json({ error: 'Internal server error', code: 'INTERNAL_ERROR' }, 500);
	});

	app.get('/api/health', (c) => c.json({ status: 'ok' }));

	app.post('/api/auth/register', async (c) => {
		const body = await readJson(c);
		const input = parseRegisterInput(body);
		const existing = await store.findUserByEmail(input.email);
		if (existing) {
			throw conflict('Email is already registered');
		}
		const now = currentDate(options);
		const user = await store.createUser({
			name: input.name,
			email: input.email,
			passwordHash: await hashPassword(input.password),
			role: 'customer',
			createdAt: toIso(now)
		});
		const token = await createSessionForUser(store, user.id, now, options);
		return c.json({ user: publicUser(user), token }, 201);
	});

	app.post('/api/auth/login', async (c) => {
		const body = await readJson(c);
		const input = parseLoginInput(body);
		const user = await store.findUserByEmail(input.email);
		if (!user || !(await verifyPassword(input.password, user.passwordHash))) {
			throw unauthenticated('Email or password is incorrect');
		}
		const now = currentDate(options);
		const token = await createSessionForUser(store, user.id, now, options);
		return c.json({ user: publicUser(user), token });
	});

	app.post('/api/auth/logout', async (c) => {
		const auth = await requireAuth(c, store, currentDate(options));
		await store.deleteSession(auth.tokenHash);
		return c.body(null, 204);
	});

	app.get('/api/me', async (c) => {
		const auth = await requireAuth(c, store, currentDate(options));
		return c.json({ user: publicUser(auth.user) });
	});

	app.get('/api/services', async (c) => {
		const includeInactive = c.req.query('all') === '1';
		if (includeInactive) {
			const auth = await requireAuth(c, store, currentDate(options));
			if (auth.user.role !== 'staff') {
				throw forbidden('Staff access required to list inactive services');
			}
		}
		const services = await store.listServices(includeInactive);
		return c.json({ services: services.map(publicService) });
	});

	app.post('/api/services', async (c) => {
		await requireStaff(c, store, currentDate(options));
		const input = parseServiceInput(await readJson(c));
		const service = await store.createService({
			id: crypto.randomUUID(),
			name: input.name,
			durationMinutes: input.durationMinutes,
			priceCents: input.priceCents,
			active: true,
			createdAt: toIso(currentDate(options))
		});
		return c.json({ service: publicService(service) }, 201);
	});

	app.patch('/api/services/:id', async (c) => {
		await requireStaff(c, store, currentDate(options));
		const patch = parseServicePatch(await readJson(c));
		const updated = await store.updateService(c.req.param('id'), patch);
		if (!updated) {
			throw notFound('Service not found');
		}
		return c.json({ service: publicService(updated) });
	});

	app.get('/api/staff', async (c) => {
		const staff = await store.listStaff();
		const result = [];
		for (const member of staff) {
			result.push(await staffWithServices(store, member));
		}
		return c.json({ staff: result });
	});

	app.get('/api/staff/me', async (c) => {
		const auth = await requireStaff(c, store, currentDate(options));
		const staff = await store.findStaffByUserId(auth.user.id);
		if (!staff) {
			throw notFound('Staff profile not found');
		}
		return c.json({ staff: await staffWithServices(store, staff) });
	});

	app.put('/api/staff/me/services', async (c) => {
		const auth = await requireStaff(c, store, currentDate(options));
		const serviceIds = parseServiceIds(await readJson(c));
		const staff = await store.findStaffByUserId(auth.user.id);
		if (!staff) {
			throw forbidden('Staff profile not found');
		}
		for (const serviceId of serviceIds) {
			const service = await store.findService(serviceId);
			if (!service) {
				throw validationError(`Unknown service: ${serviceId}`);
			}
		}
		await store.setStaffServices(staff.id, serviceIds);
		return c.json({ staff: await staffWithServices(store, staff) });
	});

	app.get('/api/availability', async (c) => {
		const serviceId = c.req.query('serviceId') ?? '';
		const staffId = c.req.query('staffId') ?? '';
		const dateRaw = c.req.query('date') ?? '';
		if (!serviceId || !staffId || !dateRaw) {
			throw validationError('serviceId, staffId, and date are required');
		}
		const date = parseDateOnly(dateRaw);
		if (!date) {
			throw validationError('date must be YYYY-MM-DD');
		}
		const service = await store.findService(serviceId);
		if (!service || !service.active) {
			throw notFound('Service not found');
		}
		const staff = await store.findStaffById(staffId);
		if (!staff || !staff.active) {
			throw notFound('Staff member not found');
		}
		const staffServices = await store.getStaffServiceIds(staffId);
		if (!staffServices.includes(serviceId)) {
			throw notFound('Staff member does not provide this service');
		}
		const bounds = dayBoundsUtc(date);
		const busy = await store.listBusyBookings(staffId, bounds.fromIso, bounds.toIso);
		const slots = generateSlots(date, service.durationMinutes, busy);
		return c.json({ date, serviceId, staffId, slots });
	});

	app.post('/api/bookings', async (c) => {
		const now = currentDate(options);
		const auth = await requireAuth(c, store, now);
		if (auth.user.role !== 'customer') {
			throw forbidden('Only customers can create bookings');
		}
		const input = parseBookingInput(await readJson(c));
		const service = await store.findService(input.serviceId);
		if (!service || !service.active) {
			throw notFound('Service not found');
		}
		const staff = await store.findStaffById(input.staffId);
		if (!staff || !staff.active) {
			throw notFound('Staff member not found');
		}
		const staffServices = await store.getStaffServiceIds(staff.id);
		if (!staffServices.includes(service.id)) {
			throw notFound('Staff member does not provide this service');
		}
		const startDate = parseIsoUtc(input.startsAt);
		if (startDate === null || startDate.getTime() <= now.getTime()) {
			throw validationError('startsAt must be a future UTC timestamp');
		}
		if (!isBookableStart(input.startsAt, service.durationMinutes)) {
			throw validationError(
				'startsAt must be a 30-minute slot between 09:00 and 17:00 UTC that fits the service'
			);
		}
		const endsAt = bookingEndsAt(input.startsAt, service.durationMinutes);
		const nowIso = toIso(now);
		const booking = await store.createBookingIfAvailable({
			id: crypto.randomUUID(),
			customerId: auth.user.id,
			staffId: staff.id,
			serviceId: service.id,
			startsAt: input.startsAt,
			endsAt,
			status: 'pending',
			notes: input.notes,
			createdAt: nowIso,
			updatedAt: nowIso
		});
		if (!booking) {
			throw conflict('Time slot is not available');
		}
		return c.json({ booking: publicBooking(booking) }, 201);
	});

	app.get('/api/bookings', async (c) => {
		const auth = await requireAuth(c, store, currentDate(options));
		const bookings =
			auth.user.role === 'staff'
				? await store.listBookings()
				: await store.listBookings(auth.user.id);
		return c.json({ bookings: bookings.slice(0, QUERY_PAGE_SIZE).map(publicBooking) });
	});

	app.get('/api/bookings/:id', async (c) => {
		const auth = await requireAuth(c, store, currentDate(options));
		const booking = await store.findBooking(c.req.param('id'));
		if (!booking) {
			throw notFound('Booking not found');
		}
		if (auth.user.role !== 'staff' && booking.customerId !== auth.user.id) {
			throw forbidden('You can only view your own bookings');
		}
		return c.json({ booking: publicBooking(booking) });
	});

	app.patch('/api/bookings/:id/status', async (c) => {
		const now = currentDate(options);
		const auth = await requireAuth(c, store, now);
		const booking = await store.findBooking(c.req.param('id'));
		if (!booking) {
			throw notFound('Booking not found');
		}
		const body = await readJson(c);
		if (!isRecord(body) || typeof body.status !== 'string') {
			throw validationError('status is required');
		}
		const status = body.status;
		const allowed: BookingStatus[] = ['confirmed', 'declined', 'cancelled'];
		if (!allowed.includes(status as BookingStatus)) {
			throw validationError('status must be confirmed, declined, or cancelled');
		}

		if (auth.user.role === 'staff') {
			if (status !== 'confirmed' && status !== 'declined') {
				throw validationError('Staff can only confirm or decline bookings');
			}
			if (booking.status !== 'pending') {
				throw conflict('Only pending bookings can be confirmed or declined');
			}
		} else {
			if (booking.customerId !== auth.user.id) {
				throw forbidden('You can only change your own bookings');
			}
			if (status !== 'cancelled') {
				throw forbidden('Customers can only cancel bookings');
			}
			if (booking.status !== 'pending' && booking.status !== 'confirmed') {
				throw conflict('This booking cannot be cancelled');
			}
			if (!canCustomerCancel(booking, now)) {
				throw validationError('Bookings can only be cancelled more than 24 hours before start');
			}
		}

		const updated = await store.updateBookingStatus(
			booking.id,
			status as BookingStatus,
			toIso(now)
		);
		if (!updated) {
			throw notFound('Booking not found');
		}
		return c.json({ booking: publicBooking(updated) });
	});

	app.all('*', async (c) => {
		if (c.req.path.startsWith('/api/')) {
			throw notFound('API route not found');
		}
		if (options.onAssetRequest) {
			return options.onAssetRequest(c.req.raw);
		}
		return c.text('Not found', 404);
	});

	return app;
}
