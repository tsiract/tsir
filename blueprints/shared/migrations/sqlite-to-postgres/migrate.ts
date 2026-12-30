#!/usr/bin/env bun
/**
 * SQLite-to-PostgreSQL data migration utility for the TSIR booking contract.
 *
 * Safety properties:
 * - Refuses to write into non-empty target tables. It never truncates or overwrites data.
 * - Runs schema creation, inserts, and verification in one PostgreSQL transaction.
 * - Converts SQLite integers for boolean columns to real PostgreSQL BOOLEAN values.
 * - Converts SQLite ISO UTC TEXT timestamps to TIMESTAMPTZ values and verifies them as instants.
 * - Validates and compares every row after insert before commit.
 */
import { Database } from "bun:sqlite";
import { SQL } from "bun";
import { readFileSync } from "node:fs";

export type ColumnType = "text" | "integer" | "boolean" | "timestamp";

export interface ColumnSpec {
  name: string;
  type: ColumnType;
}

export interface TableSpec {
  name: string;
  key: string[];
  columns: ColumnSpec[];
}

export const TABLES: TableSpec[] = [
  {
    name: "users",
    key: ["id"],
    columns: [
      { name: "id", type: "text" },
      { name: "name", type: "text" },
      { name: "email", type: "text" },
      { name: "password_hash", type: "text" },
      { name: "role", type: "text" },
      { name: "created_at", type: "timestamp" },
    ],
  },
  {
    name: "sessions",
    key: ["token_hash"],
    columns: [
      { name: "token_hash", type: "text" },
      { name: "user_id", type: "text" },
      { name: "expires_at", type: "timestamp" },
    ],
  },
  {
    name: "services",
    key: ["id"],
    columns: [
      { name: "id", type: "text" },
      { name: "name", type: "text" },
      { name: "duration_minutes", type: "integer" },
      { name: "price_cents", type: "integer" },
      { name: "active", type: "boolean" },
      { name: "created_at", type: "timestamp" },
    ],
  },
  {
    name: "staff",
    key: ["id"],
    columns: [
      { name: "id", type: "text" },
      { name: "user_id", type: "text" },
      { name: "display_name", type: "text" },
      { name: "active", type: "boolean" },
    ],
  },
  {
    name: "staff_services",
    key: ["staff_id", "service_id"],
    columns: [
      { name: "staff_id", type: "text" },
      { name: "service_id", type: "text" },
    ],
  },
  {
    name: "appointments",
    key: ["id"],
    columns: [
      { name: "id", type: "text" },
      { name: "customer_id", type: "text" },
      { name: "staff_id", type: "text" },
      { name: "service_id", type: "text" },
      { name: "starts_at", type: "timestamp" },
      { name: "ends_at", type: "timestamp" },
      { name: "status", type: "text" },
      { name: "notes", type: "text" },
      { name: "created_at", type: "timestamp" },
      { name: "updated_at", type: "timestamp" },
    ],
  },
];

const UTC_TIMESTAMP_RE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$/;

export type SourceRow = Record<string, unknown>;

export function convertValue(table: string, column: ColumnSpec, value: unknown): unknown {
  if (value === null) return null;
  switch (column.type) {
    case "text":
      if (typeof value !== "string") {
        throw new Error(`${table}.${column.name}: expected text, got ${typeof value}`);
      }
      return value;
    case "integer":
      if (typeof value !== "number" || !Number.isInteger(value)) {
        throw new Error(`${table}.${column.name}: expected integer, got ${String(value)}`);
      }
      return value;
    case "boolean":
      if (value === 1 || value === true) return true;
      if (value === 0 || value === false) return false;
      throw new Error(`${table}.${column.name}: expected 0/1 boolean, got ${String(value)}`);
    case "timestamp": {
      if (typeof value !== "string" || !UTC_TIMESTAMP_RE.test(value)) {
        throw new Error(`${table}.${column.name}: expected UTC ISO timestamp ending in Z, got ${String(value)}`);
      }
      const parsed = Date.parse(value);
      if (Number.isNaN(parsed)) {
        throw new Error(`${table}.${column.name}: invalid timestamp ${value}`);
      }
      return new Date(parsed).toISOString();
    }
  }
}

export function convertRows(table: TableSpec, rows: SourceRow[]): SourceRow[] {
  return rows.map((row) => {
    const converted: SourceRow = {};
    for (const column of table.columns) {
      if (!(column.name in row)) {
        throw new Error(`${table.name}: source row is missing column ${column.name}`);
      }
      converted[column.name] = convertValue(table.name, column, row[column.name]);
    }
    return converted;
  });
}

export function readSqlite(sqlitePath: string): Record<string, SourceRow[]> {
  const db = new Database(sqlitePath, { readonly: true });
  try {
    const existing = new Set(
      (db.query("SELECT name FROM sqlite_master WHERE type = 'table'").all() as Array<{ name: string }>).map(
        (row) => row.name,
      ),
    );
    const data: Record<string, SourceRow[]> = {};
    for (const table of TABLES) {
      if (!existing.has(table.name)) {
        throw new Error(`SQLite source is missing required table: ${table.name}`);
      }
      const columnList = table.columns.map((column) => `"${column.name}"`).join(", ");
      const order = table.key.map((name) => `"${name}"`).join(", ");
      const rows = db.query(`SELECT ${columnList} FROM "${table.name}" ORDER BY ${order}`).all() as SourceRow[];
      data[table.name] = convertRows(table, rows);
    }
    return data;
  } finally {
    db.close();
  }
}

export function splitSqlStatements(sqlText: string): string[] {
  return sqlText
    .split("\n")
    .filter((line) => !line.trim().startsWith("--"))
    .join("\n")
    .split(";")
    .map((statement) => statement.trim())
    .filter(Boolean);
}

function schemaStatements(): string[] {
  const schemaText = readFileSync(new URL("./schema.sql", import.meta.url), "utf8");
  return splitSqlStatements(schemaText);
}

async function existingTableCounts(sql: SQL): Promise<Record<string, number>> {
  const counts: Record<string, number> = {};
  for (const table of TABLES) {
    const present = await sql.unsafe(
      "SELECT COUNT(*)::int AS count FROM information_schema.tables WHERE table_schema = 'public' AND table_name = $1",
      [table.name],
    ) as Array<{ count: number }>;
    if (Number(present[0]?.count ?? 0) === 0) {
      counts[table.name] = 0;
      continue;
    }
    const rows = await sql.unsafe(`SELECT COUNT(*)::int AS count FROM "${table.name}"`) as Array<{ count: number }>;
    counts[table.name] = Number(rows[0]?.count ?? 0);
  }
  return counts;
}

function canonical(type: ColumnType, value: unknown): unknown {
  if (value === null) return null;
  switch (type) {
    case "text":
      return String(value);
    case "integer":
      return Number(value);
    case "boolean":
      if (value === true || value === 1 || value === "1" || value === "true") return 1;
      if (value === false || value === 0 || value === "0" || value === "false") return 0;
      return `unexpected:${String(value)}`;
    case "timestamp": {
      const parsed = value instanceof Date ? value.getTime() : Date.parse(String(value));
      return Number.isNaN(parsed) ? `invalid:${String(value)}` : parsed;
    }
  }
}

function canonicalRows(table: TableSpec, rows: SourceRow[]): string {
  const keyList = table.key;
  return JSON.stringify(
    rows
      .map((row) => {
        const normalized: SourceRow = {};
        for (const column of table.columns) {
          normalized[column.name] = canonical(column.type, row[column.name]);
        }
        return normalized;
      })
      .sort((left, right) => {
        for (const key of keyList) {
          const compare = String(left[key]).localeCompare(String(right[key]));
          if (compare !== 0) return compare;
        }
        return 0;
      }),
  );
}

export async function verifyMigration(sql: SQL, source: Record<string, SourceRow[]>): Promise<void> {
  for (const table of TABLES) {
    const columnList = table.columns.map((column) => `"${column.name}"`).join(", ");
    const order = table.key.map((name) => `"${name}"`).join(", ");
    const targetRows = await sql.unsafe(
      `SELECT ${columnList} FROM "${table.name}" ORDER BY ${order}`,
    ) as SourceRow[];
    if (targetRows.length !== source[table.name].length) {
      throw new Error(
        `Verification failed for ${table.name}: source ${source[table.name].length} rows, target ${targetRows.length} rows`,
      );
    }
    if (canonicalRows(table, targetRows) !== canonicalRows(table, source[table.name])) {
      throw new Error(`Verification failed for ${table.name}: row data differs between SQLite and PostgreSQL`);
    }
  }
}

export interface MigrateOptions {
  sqlitePath: string;
  postgresUrl: string;
  dryRun?: boolean;
  verify?: boolean;
  log?: (line: string) => void;
}

export interface MigrateResult {
  dryRun: boolean;
  rows: number;
  tables: Record<string, number>;
  verified: boolean;
}

export async function migrate(options: MigrateOptions): Promise<MigrateResult> {
  const source = readSqlite(options.sqlitePath);
  const tableCounts = Object.fromEntries(TABLES.map((table) => [table.name, source[table.name].length]));
  const totalRows = Object.values(tableCounts).reduce((sum, count) => sum + count, 0);
  const log = options.log ?? (() => {});

  if (options.dryRun) {
    const probe = new SQL(options.postgresUrl);
    try {
      const counts = await existingTableCounts(probe);
      const nonEmpty = Object.entries(counts).filter(([, count]) => count > 0);
      if (nonEmpty.length > 0) {
        throw new Error(
          `Target is not empty (${nonEmpty.map(([name, count]) => `${name}=${count}`).join(", ")}). Refusing to overwrite data.`,
        );
      }
      log(`Dry run: ${totalRows} rows in ${TABLES.length} tables are ready to migrate. No writes were made.`);
    } finally {
      await probe.close();
    }
    return { dryRun: true, rows: totalRows, tables: tableCounts, verified: false };
  }

  const sql = new SQL(options.postgresUrl);
  try {
    await sql.begin(async (tx) => {
      for (const statement of schemaStatements()) {
        await tx.unsafe(statement);
      }
      for (const table of TABLES) {
        await tx.unsafe(`LOCK TABLE "${table.name}" IN ACCESS EXCLUSIVE MODE`);
      }
      const counts = await existingTableCounts(tx as unknown as SQL);
      const nonEmpty = Object.entries(counts).filter(([, count]) => count > 0);
      if (nonEmpty.length > 0) {
        throw new Error(
          `Target is not empty (${nonEmpty.map(([name, count]) => `${name}=${count}`).join(", ")}). Refusing to overwrite data.`,
        );
      }
      for (const table of TABLES) {
        const columnList = table.columns.map((column) => `"${column.name}"`).join(", ");
        const placeholders = table.columns.map((_, index) => `$${index + 1}`).join(", ");
        const insert = `INSERT INTO "${table.name}" (${columnList}) VALUES (${placeholders})`;
        for (const row of source[table.name]) {
          const values = table.columns.map((column) => row[column.name]);
          await tx.unsafe(insert, values as Array<boolean | number | string | null>);
        }
        log(`Copied ${source[table.name].length} rows to ${table.name}`);
      }
      if (options.verify !== false) {
        await verifyMigration(tx as unknown as SQL, source);
        log("Verified row counts and all column values against SQLite.");
      }
    });
    return {
      dryRun: false,
      rows: totalRows,
      tables: tableCounts,
      verified: options.verify !== false,
    };
  } finally {
    await sql.close();
  }
}

function parseArgs(args: string[]): MigrateOptions | null {
  let sqlitePath: string | undefined;
  let postgresUrl: string | undefined;
  let dryRun = false;
  let verify = true;
  for (let index = 0; index < args.length; index += 1) {
    const arg = args[index];
    if (arg === "--sqlite") sqlitePath = args[++index];
    else if (arg === "--postgres") postgresUrl = args[++index];
    else if (arg === "--dry-run") dryRun = true;
    else if (arg === "--no-verify") verify = false;
    else if (arg === "--help" || arg === "-h") return null;
    else throw new Error(`Unknown argument: ${arg}`);
  }
  if (!sqlitePath || !postgresUrl) {
    throw new Error("Usage: bun migrate.ts --sqlite <path> --postgres <postgres-url> [--dry-run] [--no-verify]");
  }
  return { sqlitePath, postgresUrl, dryRun, verify, log: (line) => console.log(line) };
}

if (import.meta.main) {
  try {
    const options = parseArgs(process.argv.slice(2));
    if (!options) {
      console.log("Usage: bun migrate.ts --sqlite <path> --postgres <postgres-url> [--dry-run] [--no-verify]");
      process.exit(0);
    }
    const result = await migrate(options);
    console.log(JSON.stringify(result));
  } catch (error) {
    console.error(`Migration failed: ${error instanceof Error ? error.message : String(error)}`);
    process.exit(1);
  }
}
