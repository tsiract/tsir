import { conflict } from '../errors';
import type {
	BookingRecord,
	BookingStatus,
	Role,
	ServiceRecord,
	SessionRecord,
	StaffRecord,
	UserRecord
} from '../types';
import type {
	BookingStore,
	CreateBookingInput,
	CreateServiceInput,
	CreateUserInput,
	ServiceUpdate
} from './ports';
import type { SqlExecutor } from './executor';

type Row = Record<string, unknown>;

function isUniqueViolation(error: unknown): boolean {
	const message = error instanceof Error ? error.message : String(error);
	const lower = message.toLowerCase();
	return lower.includes('unique') || lower.includes('constraint');
}

function mapUser(row: Row): UserRecord {
	return {
		id: String(row.id),
		name: String(row.name),
		email: String(row.email),
		passwordHash: String(row.password_hash),
		role: String(row.role) as Role,
		createdAt: String(row.created_at)
	};
}

function mapSession(row: Row): SessionRecord {
	return {
		tokenHash: String(row.token_hash),
		userId: String(row.user_id),
		expiresAt: String(row.expires_at)
	};
}

function mapService(row: Row): ServiceRecord {
	return {
		id: String(row.id),
		name: String(row.name),
		durationMinutes: Number(row.duration_minutes),
		priceCents: Number(row.price_cents),
		active: Number(row.active) === 1,
		createdAt: String(row.created_at)
	};
}

function mapStaff(row: Row): StaffRecord {
	return {
		id: String(row.id),
		userId: String(row.user_id),
		name: String(row.display_name),
		active: Number(row.active) === 1
	};
}

function mapBooking(row: Row): BookingRecord {
	return {
		id: String(row.id),
		customerId: String(row.customer_id),
		staffId: String(row.staff_id),
		serviceId: String(row.service_id),
		startsAt: String(row.starts_at),
		endsAt: String(row.ends_at),
		status: String(row.status) as BookingStatus,
		notes: String(row.notes ?? ''),
		createdAt: String(row.created_at),
		updatedAt: String(row.updated_at)
	};
}

/**
 * Shared SQL implementation of BookingStore for SQLite-compatible engines.
 * Used by the D1 adapter in production and by the bun:sqlite adapter in tests.
 * Engine-specific SQL stays here, never in business rules or routes.
 */
export class SqlBookingStore implements BookingStore {
	constructor(private readonly db: SqlExecutor) {}

	async createUser(input: CreateUserInput): Promise<UserRecord> {
		const record: UserRecord = {
			id: crypto.randomUUID(),
			name: input.name,
			email: input.email,
			passwordHash: input.passwordHash,
			role: input.role,
			createdAt: input.createdAt
		};
		try {
			await this.db.run(
				'INSERT INTO users (id, name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?, ?)',
				[record.id, record.name, record.email, record.passwordHash, record.role, record.createdAt]
			);
		} catch (error) {
			if (isUniqueViolation(error)) {
				throw conflict('Email is already registered');
			}
			throw error;
		}
		return record;
	}

	async findUserByEmail(email: string): Promise<UserRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM users WHERE email = ?', [email]);
		return row ? mapUser(row) : null;
	}

	async findUserById(id: string): Promise<UserRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM users WHERE id = ?', [id]);
		return row ? mapUser(row) : null;
	}

	async createSession(input: SessionRecord): Promise<void> {
		await this.db.run('INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)', [
			input.tokenHash,
			input.userId,
			input.expiresAt
		]);
	}

	async findSession(tokenHash: string): Promise<SessionRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM sessions WHERE token_hash = ?', [
			tokenHash
		]);
		return row ? mapSession(row) : null;
	}

	async deleteSession(tokenHash: string): Promise<void> {
		await this.db.run('DELETE FROM sessions WHERE token_hash = ?', [tokenHash]);
	}

	async deleteExpiredSessions(nowIso: string): Promise<void> {
		await this.db.run('DELETE FROM sessions WHERE expires_at <= ?', [nowIso]);
	}

	async listServices(includeInactive: boolean): Promise<ServiceRecord[]> {
		const sql = includeInactive
			? 'SELECT * FROM services ORDER BY name'
			: 'SELECT * FROM services WHERE active = 1 ORDER BY name';
		const rows = await this.db.all<Row>(sql);
		return rows.map(mapService);
	}

	async findService(id: string): Promise<ServiceRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM services WHERE id = ?', [id]);
		return row ? mapService(row) : null;
	}

	async createService(input: CreateServiceInput): Promise<ServiceRecord> {
		const record: ServiceRecord = {
			id: input.id,
			name: input.name,
			durationMinutes: input.durationMinutes,
			priceCents: input.priceCents,
			active: input.active,
			createdAt: input.createdAt
		};
		await this.db.run(
			'INSERT INTO services (id, name, duration_minutes, price_cents, active, created_at) VALUES (?, ?, ?, ?, ?, ?)',
			[
				record.id,
				record.name,
				record.durationMinutes,
				record.priceCents,
				record.active ? 1 : 0,
				record.createdAt
			]
		);
		return record;
	}

	async updateService(id: string, patch: ServiceUpdate): Promise<ServiceRecord | null> {
		const sets: string[] = [];
		const params: unknown[] = [];
		if (patch.name !== undefined) {
			sets.push('name = ?');
			params.push(patch.name);
		}
		if (patch.durationMinutes !== undefined) {
			sets.push('duration_minutes = ?');
			params.push(patch.durationMinutes);
		}
		if (patch.priceCents !== undefined) {
			sets.push('price_cents = ?');
			params.push(patch.priceCents);
		}
		if (patch.active !== undefined) {
			sets.push('active = ?');
			params.push(patch.active ? 1 : 0);
		}
		if (sets.length === 0) {
			return this.findService(id);
		}
		const existing = await this.findService(id);
		if (!existing) {
			return null;
		}
		await this.db.run(`UPDATE services SET ${sets.join(', ')} WHERE id = ?`, [...params, id]);
		return this.findService(id);
	}

	async listStaff(): Promise<StaffRecord[]> {
		const rows = await this.db.all<Row>(
			'SELECT * FROM staff WHERE active = 1 ORDER BY display_name'
		);
		return rows.map(mapStaff);
	}

	async findStaffById(id: string): Promise<StaffRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM staff WHERE id = ?', [id]);
		return row ? mapStaff(row) : null;
	}

	async findStaffByUserId(userId: string): Promise<StaffRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM staff WHERE user_id = ?', [userId]);
		return row ? mapStaff(row) : null;
	}

	async getStaffServiceIds(staffId: string): Promise<string[]> {
		const rows = await this.db.all<Row>(
			'SELECT service_id FROM staff_services WHERE staff_id = ? ORDER BY service_id',
			[staffId]
		);
		return rows.map((row) => String(row.service_id));
	}

	async setStaffServices(staffId: string, serviceIds: string[]): Promise<void> {
		await this.db.run('DELETE FROM staff_services WHERE staff_id = ?', [staffId]);
		for (const serviceId of serviceIds) {
			await this.db.run('INSERT INTO staff_services (staff_id, service_id) VALUES (?, ?)', [
				staffId,
				serviceId
			]);
		}
	}

	async listBookings(customerId?: string): Promise<BookingRecord[]> {
		if (customerId === undefined) {
			const rows = await this.db.all<Row>('SELECT * FROM appointments ORDER BY starts_at DESC');
			return rows.map(mapBooking);
		}
		const rows = await this.db.all<Row>(
			'SELECT * FROM appointments WHERE customer_id = ? ORDER BY starts_at DESC',
			[customerId]
		);
		return rows.map(mapBooking);
	}

	async findBooking(id: string): Promise<BookingRecord | null> {
		const row = await this.db.first<Row>('SELECT * FROM appointments WHERE id = ?', [id]);
		return row ? mapBooking(row) : null;
	}

	async listBusyBookings(
		staffId: string,
		fromIso: string,
		toIso: string
	): Promise<BookingRecord[]> {
		const rows = await this.db.all<Row>(
			`SELECT * FROM appointments
			 WHERE staff_id = ? AND status IN ('pending', 'confirmed')
			   AND starts_at < ? AND ends_at > ?
			 ORDER BY starts_at`,
			[staffId, toIso, fromIso]
		);
		return rows.map(mapBooking);
	}

	async createBookingIfAvailable(input: CreateBookingInput): Promise<BookingRecord | null> {
		const record: BookingRecord = { ...input };
		// One INSERT ... SELECT ... WHERE NOT EXISTS statement is atomic in SQLite:
		// the overlap check and the write use the same statement, so concurrent
		// requests cannot double-book a slot.
		const changed = await this.db.run(
			`INSERT INTO appointments
			 (id, customer_id, staff_id, service_id, starts_at, ends_at, status, notes, created_at, updated_at)
			 SELECT ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
			 WHERE NOT EXISTS (
			   SELECT 1 FROM appointments
			   WHERE staff_id = ? AND status IN ('pending', 'confirmed')
			     AND starts_at < ? AND ends_at > ?
			 )`,
			[
				record.id,
				record.customerId,
				record.staffId,
				record.serviceId,
				record.startsAt,
				record.endsAt,
				record.status,
				record.notes,
				record.createdAt,
				record.updatedAt,
				record.staffId,
				record.endsAt,
				record.startsAt
			]
		);
		return changed > 0 ? record : null;
	}

	async updateBookingStatus(
		id: string,
		status: BookingStatus,
		updatedAt: string
	): Promise<BookingRecord | null> {
		await this.db.run('UPDATE appointments SET status = ?, updated_at = ? WHERE id = ?', [
			status,
			updatedAt,
			id
		]);
		return this.findBooking(id);
	}
}
