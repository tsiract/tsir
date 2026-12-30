export type Role = 'customer' | 'staff';
export type BookingStatus = 'pending' | 'confirmed' | 'declined' | 'cancelled';

export interface UserRecord {
	id: string;
	name: string;
	email: string;
	passwordHash: string;
	role: Role;
	createdAt: string;
}

export interface SessionRecord {
	tokenHash: string;
	userId: string;
	expiresAt: string;
}

export interface ServiceRecord {
	id: string;
	name: string;
	durationMinutes: number;
	priceCents: number;
	active: boolean;
	createdAt: string;
}

export interface StaffRecord {
	id: string;
	userId: string;
	name: string;
	active: boolean;
}

export interface BookingRecord {
	id: string;
	customerId: string;
	staffId: string;
	serviceId: string;
	startsAt: string;
	endsAt: string;
	status: BookingStatus;
	notes: string;
	createdAt: string;
	updatedAt: string;
}

export interface Bindings {
	DB: D1Database;
	ASSETS: Fetcher;
	SESSION_TTL_HOURS?: string;
}
