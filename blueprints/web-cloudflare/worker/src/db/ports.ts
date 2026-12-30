import type {
	BookingRecord,
	BookingStatus,
	Role,
	ServiceRecord,
	SessionRecord,
	StaffRecord,
	UserRecord
} from '../types';

export interface CreateUserInput {
	name: string;
	email: string;
	passwordHash: string;
	role: Role;
	createdAt: string;
}

export interface CreateServiceInput {
	id: string;
	name: string;
	durationMinutes: number;
	priceCents: number;
	active: boolean;
	createdAt: string;
}

export interface ServiceUpdate {
	name?: string;
	durationMinutes?: number;
	priceCents?: number;
	active?: boolean;
}

export interface CreateBookingInput {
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

/**
 * Persistence boundary. Business logic depends only on this interface.
 * Implementations: Cloudflare D1 (production) and SQLite via bun:sqlite (tests/local).
 * A PostgreSQL adapter can implement the same interface without touching routes or rules.
 */
export interface BookingStore {
	createUser(input: CreateUserInput): Promise<UserRecord>;
	findUserByEmail(email: string): Promise<UserRecord | null>;
	findUserById(id: string): Promise<UserRecord | null>;

	createSession(input: SessionRecord): Promise<void>;
	findSession(tokenHash: string): Promise<SessionRecord | null>;
	deleteSession(tokenHash: string): Promise<void>;
	deleteExpiredSessions(nowIso: string): Promise<void>;

	listServices(includeInactive: boolean): Promise<ServiceRecord[]>;
	findService(id: string): Promise<ServiceRecord | null>;
	createService(input: CreateServiceInput): Promise<ServiceRecord>;
	updateService(id: string, patch: ServiceUpdate): Promise<ServiceRecord | null>;

	listStaff(): Promise<StaffRecord[]>;
	findStaffById(id: string): Promise<StaffRecord | null>;
	findStaffByUserId(userId: string): Promise<StaffRecord | null>;
	getStaffServiceIds(staffId: string): Promise<string[]>;
	setStaffServices(staffId: string, serviceIds: string[]): Promise<void>;

	listBookings(customerId?: string): Promise<BookingRecord[]>;
	findBooking(id: string): Promise<BookingRecord | null>;
	listBusyBookings(staffId: string, fromIso: string, toIso: string): Promise<BookingRecord[]>;
	/**
	 * Atomically inserts the booking only when no overlapping pending/confirmed
	 * booking exists for the same staff member. Returns null when the slot is taken.
	 */
	createBookingIfAvailable(input: CreateBookingInput): Promise<BookingRecord | null>;
	updateBookingStatus(
		id: string,
		status: BookingStatus,
		updatedAt: string
	): Promise<BookingRecord | null>;
}
