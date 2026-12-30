export type Role = 'customer' | 'staff';
export type BookingStatus = 'pending' | 'confirmed' | 'declined' | 'cancelled';

export interface User {
	id: string;
	name: string;
	email: string;
	role: Role;
}

export interface Service {
	id: string;
	name: string;
	durationMinutes: number;
	priceCents: number;
	active: boolean;
}

export interface Staff {
	id: string;
	name: string;
	serviceIds: string[];
}

export interface Booking {
	id: string;
	customerId: string;
	serviceId: string;
	staffId: string;
	startsAt: string;
	endsAt: string;
	status: BookingStatus;
	notes: string;
	createdAt: string;
	updatedAt: string;
}

export interface AuthResponse {
	user: User;
	token: string;
}

export interface AvailabilityResponse {
	date: string;
	serviceId: string;
	staffId: string;
	slots: string[];
}
