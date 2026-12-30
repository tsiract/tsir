import { validateEmail } from './validate';

export interface BookingRequest {
	email: string;
	serviceId: number;
	startsAt: string;
}

export function handleBooking(request: BookingRequest): { status: number; body: unknown } {
	// Bug: invalid email falls through and throws, which the caller turns into HTTP 500.
	if (!validateEmail(request.email)) {
		throw new Error('Invalid email');
	}
	return { status: 201, body: { ok: true, email: request.email.trim() } };
}
