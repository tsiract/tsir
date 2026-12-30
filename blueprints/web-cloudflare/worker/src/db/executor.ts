export interface SqlExecutor {
	all<T extends Record<string, unknown>>(sql: string, params?: unknown[]): Promise<T[]>;
	first<T extends Record<string, unknown>>(sql: string, params?: unknown[]): Promise<T | null>;
	/** Runs a statement and returns the number of changed rows. */
	run(sql: string, params?: unknown[]): Promise<number>;
}
