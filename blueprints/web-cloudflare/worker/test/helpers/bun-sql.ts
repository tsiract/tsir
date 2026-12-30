import { Database } from 'bun:sqlite';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { SqlExecutor } from '../../src/db/executor';
import { SqlBookingStore } from '../../src/db/sql-store';

export class BunSqlExecutor implements SqlExecutor {
	constructor(private readonly db: Database) {}

	async all<T extends Record<string, unknown>>(sql: string, params: unknown[] = []): Promise<T[]> {
		return this.db.query(sql).all(...(params as (string | number | null)[])) as T[];
	}

	async first<T extends Record<string, unknown>>(
		sql: string,
		params: unknown[] = []
	): Promise<T | null> {
		const row = this.db.query(sql).get(...(params as (string | number | null)[])) as T | null;
		return row ?? null;
	}

	async run(sql: string, params: unknown[] = []): Promise<number> {
		const result = this.db.query(sql).run(...(params as (string | number | null)[]));
		return result.changes;
	}
}

export function createTestDb() {
	const db = new Database(':memory:');
	db.exec('PRAGMA foreign_keys = ON');
	const migrationPath = resolve(import.meta.dir, '../../../migrations/0001_init.sql');
	db.exec(readFileSync(migrationPath, 'utf8'));
	const store = new SqlBookingStore(new BunSqlExecutor(db));
	return { db, store };
}

export function promoteToStaff(
	db: Database,
	userId: string,
	displayName: string,
	serviceIds: string[] = []
): string {
	db.query("UPDATE users SET role = 'staff' WHERE id = ?").run(userId);
	const staffId = crypto.randomUUID();
	db.query('INSERT INTO staff (id, user_id, display_name, active) VALUES (?, ?, ?, 1)').run(
		staffId,
		userId,
		displayName
	);
	for (const serviceId of serviceIds) {
		db.query('INSERT INTO staff_services (staff_id, service_id) VALUES (?, ?)').run(
			staffId,
			serviceId
		);
	}
	return staffId;
}
