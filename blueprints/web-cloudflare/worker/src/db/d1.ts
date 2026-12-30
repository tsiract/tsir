import type { BookingStore } from './ports';
import type { SqlExecutor } from './executor';
import { SqlBookingStore } from './sql-store';

export class D1SqlExecutor implements SqlExecutor {
	constructor(private readonly db: D1Database) {}

	async all<T extends Record<string, unknown>>(sql: string, params: unknown[] = []): Promise<T[]> {
		const result = await this.db
			.prepare(sql)
			.bind(...params)
			.all<T>();
		return result.results ?? [];
	}

	async first<T extends Record<string, unknown>>(
		sql: string,
		params: unknown[] = []
	): Promise<T | null> {
		const row = await this.db
			.prepare(sql)
			.bind(...params)
			.first<T>();
		return row ?? null;
	}

	async run(sql: string, params: unknown[] = []): Promise<number> {
		const result = await this.db
			.prepare(sql)
			.bind(...params)
			.run();
		return result.meta.changes ?? 0;
	}
}

export function createD1Store(db: D1Database): BookingStore {
	return new SqlBookingStore(new D1SqlExecutor(db));
}
