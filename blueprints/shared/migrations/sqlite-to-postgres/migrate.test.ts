import { afterAll, beforeEach, describe, expect, test } from "bun:test";
import { Database } from "bun:sqlite";
import { SQL } from "bun";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { TABLES, convertRows, migrate, splitSqlStatements, verifyMigration } from "./migrate";

const PG_URL = process.env.TEST_POSTGRES_URL;
const pgTest = PG_URL ? test : test.skip;
const dirs: string[] = [];

afterAll(() => {
  for (const dir of dirs) rmSync(dir, { recursive: true, force: true });
});

function fixture(extraSql = ""): string {
  const dir = mkdtempSync(join(tmpdir(), "tsir-sqlite-"));
  dirs.push(dir);
  const path = join(dir, "booking.sqlite");
  const db = new Database(path);
  db.exec(`
    CREATE TABLE users (id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, role TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE sessions (token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, expires_at TEXT NOT NULL);
    CREATE TABLE services (id TEXT PRIMARY KEY, name TEXT NOT NULL, duration_minutes INTEGER NOT NULL, price_cents INTEGER NOT NULL, active INTEGER NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE staff (id TEXT PRIMARY KEY, user_id TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL, active INTEGER NOT NULL);
    CREATE TABLE staff_services (staff_id TEXT NOT NULL, service_id TEXT NOT NULL, PRIMARY KEY (staff_id, service_id));
    CREATE TABLE appointments (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, staff_id TEXT NOT NULL, service_id TEXT NOT NULL, starts_at TEXT NOT NULL, ends_at TEXT NOT NULL, status TEXT NOT NULL, notes TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    INSERT INTO users VALUES ('u-staff', 'Mika Staff', 'staff@example.test', 'hash-staff', 'staff', '2026-12-01T08:00:00Z');
    INSERT INTO users VALUES ('u-customer', 'Ana Customer', 'ana@example.test', 'hash-customer', 'customer', '2026-12-01T08:05:00Z');
    INSERT INTO sessions VALUES ('token-hash-1', 'u-staff', '2026-12-08T08:00:00Z');
    INSERT INTO services VALUES ('s-1', 'Haircut', 45, 35000, 1, '2026-12-01T08:10:00Z');
    INSERT INTO services VALUES ('s-2', 'Retired Service', 30, 0, 0, '2026-12-01T08:11:00Z');
    INSERT INTO staff VALUES ('st-1', 'u-staff', 'Mika Staff', 1);
    INSERT INTO staff_services VALUES ('st-1', 's-1');
    INSERT INTO appointments VALUES ('b-1', 'u-customer', 'st-1', 's-1', '2026-12-02T10:00:00Z', '2026-12-02T10:45:00Z', 'pending', '', '2026-12-01T09:00:00Z', '2026-12-01T09:00:00Z');
    ${extraSql}
  `);
  db.close();
  return path;
}

async function resetTarget(): Promise<void> {
  const sql = new SQL(PG_URL!);
  try {
    await sql.unsafe("DROP TABLE IF EXISTS staff_services, appointments, sessions, staff, services, users CASCADE");
  } finally {
    await sql.close();
  }
}

beforeEach(async () => {
  if (PG_URL) await resetTarget();
});

describe("conversion", () => {
  test("maps boolean integers and UTC timestamps with explicit types", () => {
    const rows = convertRows(TABLES[2], [
      {
        id: "s-1",
        name: "Haircut",
        duration_minutes: 45,
        price_cents: 35000,
        active: 1,
        created_at: "2026-12-01T08:10:00Z",
      },
      {
        id: "s-2",
        name: "Retired",
        duration_minutes: 30,
        price_cents: 0,
        active: 0,
        created_at: "2026-12-01T08:11:00Z",
      },
    ]);
    expect(rows[0].active).toBe(true);
    expect(rows[1].active).toBe(false);
    expect(rows[0].created_at).toBe("2026-12-01T08:10:00.000Z");
  });

  test("rejects invalid boolean values and non-UTC timestamps", () => {
    const service = TABLES[2];
    expect(() =>
      convertRows(service, [
        { id: "s-1", name: "Bad", duration_minutes: 30, price_cents: 0, active: 2, created_at: "2026-12-01T08:10:00Z" },
      ]),
    ).toThrow("expected 0/1 boolean");
    expect(() =>
      convertRows(service, [
        {
          id: "s-1",
          name: "Bad",
          duration_minutes: 30,
          price_cents: 0,
          active: 1,
          created_at: "2026-12-01T08:10:00+02:00",
        },
      ]),
    ).toThrow("UTC ISO timestamp");
    expect(() =>
      convertRows(service, [
        { id: "s-1", name: "Bad", duration_minutes: "30", price_cents: 0, active: 1, created_at: "2026-12-01T08:10:00Z" },
      ]),
    ).toThrow("expected integer");
  });

  test("splits schema statements and drops comments", () => {
    const statements = splitSqlStatements("-- comment\nCREATE TABLE a (id TEXT);\nCREATE INDEX b ON a (id);");
    expect(statements).toHaveLength(2);
    expect(statements[0].startsWith("CREATE TABLE")).toBe(true);
  });
});

describe("PostgreSQL migration", () => {
  pgTest("dry run validates the source and writes nothing", async () => {
    const source = fixture();
    const result = await migrate({ sqlitePath: source, postgresUrl: PG_URL!, dryRun: true });
    expect(result.dryRun).toBe(true);
    expect(result.rows).toBe(8);
    expect(result.tables).toEqual({
      users: 2,
      sessions: 1,
      services: 2,
      staff: 1,
      staff_services: 1,
      appointments: 1,
    });
    const sql = new SQL(PG_URL!);
    try {
      const present = await sql.unsafe(
        "SELECT COUNT(*)::int AS count FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'users'",
      ) as Array<{ count: number }>;
      expect(Number(present[0].count)).toBe(0);
    } finally {
      await sql.close();
    }
  });

  pgTest("migrates all tables, maps types, and verifies row data", async () => {
    const source = fixture();
    const result = await migrate({ sqlitePath: source, postgresUrl: PG_URL!, log: () => {} });
    expect(result.dryRun).toBe(false);
    expect(result.rows).toBe(8);
    expect(result.verified).toBe(true);

    const sql = new SQL(PG_URL!);
    try {
      const services = await sql.unsafe("SELECT id, active, created_at FROM services ORDER BY id") as Array<{
        id: string;
        active: boolean;
        created_at: string | Date;
      }>;
      expect(services).toHaveLength(2);
      expect(services[0].active).toBe(true);
      expect(services[1].active).toBe(false);
      expect(typeof services[0].active).toBe("boolean");
      expect(new Date(services[0].created_at).toISOString()).toBe("2026-12-01T08:10:00.000Z");

      const appointments = await sql.unsafe("SELECT id, starts_at, status FROM appointments") as Array<{
        id: string;
        starts_at: string | Date;
        status: string;
      }>;
      expect(appointments).toHaveLength(1);
      expect(appointments[0].status).toBe("pending");
      expect(new Date(appointments[0].starts_at).toISOString()).toBe("2026-12-02T10:00:00.000Z");
    } finally {
      await sql.close();
    }
  });

  pgTest("refuses a non-empty target and keeps existing rows", async () => {
    const source = fixture();
    await migrate({ sqlitePath: source, postgresUrl: PG_URL!, log: () => {} });
    await expect(migrate({ sqlitePath: source, postgresUrl: PG_URL!, log: () => {} })).rejects.toThrow(
      "Target is not empty",
    );
    const sql = new SQL(PG_URL!);
    try {
      const rows = await sql.unsafe("SELECT COUNT(*)::int AS count FROM users") as Array<{ count: number }>;
      expect(Number(rows[0].count)).toBe(2);
    } finally {
      await sql.close();
    }
  });

  pgTest("rolls back schema and rows on an invalid source row", async () => {
    const bad = fixture(
      "INSERT INTO staff VALUES ('st-2', 'missing-user', 'Ghost', 1);",
    );
    await expect(migrate({ sqlitePath: bad, postgresUrl: PG_URL!, log: () => {} })).rejects.toThrow();
    const sql = new SQL(PG_URL!);
    try {
      const present = await sql.unsafe(
        "SELECT COUNT(*)::int AS count FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'users'",
      ) as Array<{ count: number }>;
      expect(Number(present[0].count)).toBe(0);
    } finally {
      await sql.close();
    }
    const good = fixture();
    const result = await migrate({ sqlitePath: good, postgresUrl: PG_URL!, log: () => {} });
    expect(result.verified).toBe(true);
  });

  pgTest("verifyMigration detects a target row difference", async () => {
    const source = fixture();
    await migrate({ sqlitePath: source, postgresUrl: PG_URL!, log: () => {} });
    const sql = new SQL(PG_URL!);
    try {
      await sql.unsafe("UPDATE users SET name = 'Changed' WHERE id = 'u-staff'");
      await expect(
        verifyMigration(sql, {
          users: [
            { id: "u-staff", name: "Mika Staff", email: "staff@example.test", password_hash: "hash-staff", role: "staff", created_at: "2026-12-01T08:00:00.000Z" },
            { id: "u-customer", name: "Ana Customer", email: "ana@example.test", password_hash: "hash-customer", role: "customer", created_at: "2026-12-01T08:05:00.000Z" },
          ],
          sessions: [],
          services: [],
          staff: [],
          staff_services: [],
          appointments: [],
        }),
      ).rejects.toThrow("Verification failed");
    } finally {
      await sql.close();
    }
  });
});
