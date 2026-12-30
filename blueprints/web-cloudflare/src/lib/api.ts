import type {
	AuthResponse,
	AvailabilityResponse,
	Booking,
	BookingStatus,
	Service,
	Staff,
	User
} from './types';

const API_BASE = (import.meta.env.VITE_API_BASE ?? '').replace(/\/$/, '');

export class ApiError extends Error {
	constructor(
		readonly status: number,
		readonly code: string,
		message: string
	) {
		super(message);
		this.name = 'ApiError';
	}
}

interface RequestOptions {
	method?: string;
	body?: unknown;
	token?: string;
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
	const headers: Record<string, string> = { Accept: 'application/json' };
	if (options.body !== undefined) {
		headers['Content-Type'] = 'application/json';
	}
	if (options.token) {
		headers.Authorization = `Bearer ${options.token}`;
	}
	let response: Response;
	try {
		response = await fetch(`${API_BASE}${path}`, {
			method: options.method ?? 'GET',
			headers,
			body: options.body === undefined ? undefined : JSON.stringify(options.body)
		});
	} catch {
		throw new ApiError(0, 'NETWORK_ERROR', 'Network error. Check your connection and try again.');
	}
	if (response.status === 204) {
		return undefined as T;
	}
	let payload: unknown = null;
	try {
		payload = await response.json();
	} catch {
		payload = null;
	}
	if (!response.ok) {
		const record =
			typeof payload === 'object' && payload !== null ? (payload as Record<string, unknown>) : {};
		const message = typeof record.error === 'string' ? record.error : 'Request failed';
		const code = typeof record.code === 'string' ? record.code : `HTTP_${response.status}`;
		throw new ApiError(response.status, code, message);
	}
	return payload as T;
}

export function register(input: {
	name: string;
	email: string;
	password: string;
}): Promise<AuthResponse> {
	return request('/api/auth/register', { method: 'POST', body: input });
}

export function login(input: { email: string; password: string }): Promise<AuthResponse> {
	return request('/api/auth/login', { method: 'POST', body: input });
}

export function logout(token: string): Promise<void> {
	return request('/api/auth/logout', { method: 'POST', token });
}

export function me(token: string): Promise<{ user: User }> {
	return request('/api/me', { token });
}

export function listServices(
	token?: string,
	includeInactive = false
): Promise<{ services: Service[] }> {
	const path = includeInactive ? '/api/services?all=1' : '/api/services';
	return request(path, { token });
}

export function createService(
	token: string,
	input: { name: string; durationMinutes: number; priceCents?: number }
): Promise<{ service: Service }> {
	return request('/api/services', { method: 'POST', body: input, token });
}

export function updateService(
	token: string,
	id: string,
	patch: { name?: string; durationMinutes?: number; priceCents?: number; active?: boolean }
): Promise<{ service: Service }> {
	return request(`/api/services/${encodeURIComponent(id)}`, {
		method: 'PATCH',
		body: patch,
		token
	});
}

export function listStaff(): Promise<{ staff: Staff[] }> {
	return request('/api/staff');
}

export function myStaffProfile(token: string): Promise<{ staff: Staff }> {
	return request('/api/staff/me', { token });
}

export function setMyServices(token: string, serviceIds: string[]): Promise<{ staff: Staff }> {
	return request('/api/staff/me/services', { method: 'PUT', body: { serviceIds }, token });
}

export function getAvailability(input: {
	serviceId: string;
	staffId: string;
	date: string;
}): Promise<AvailabilityResponse> {
	const params = new URLSearchParams(input);
	return request(`/api/availability?${params.toString()}`);
}

export function createBooking(
	token: string,
	input: { serviceId: string; staffId: string; startsAt: string; notes?: string }
): Promise<{ booking: Booking }> {
	return request('/api/bookings', { method: 'POST', body: input, token });
}

export function listBookings(token: string): Promise<{ bookings: Booking[] }> {
	return request('/api/bookings', { token });
}

export function getBooking(token: string, id: string): Promise<{ booking: Booking }> {
	return request(`/api/bookings/${encodeURIComponent(id)}`, { token });
}

export function updateBookingStatus(
	token: string,
	id: string,
	status: BookingStatus
): Promise<{ booking: Booking }> {
	return request(`/api/bookings/${encodeURIComponent(id)}/status`, {
		method: 'PATCH',
		body: { status },
		token
	});
}
