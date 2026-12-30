// Generates db/seed.sql for local development and tests.
// Run: bun scripts/make-seed.ts > db/seed.sql
import { hashPassword } from '../worker/src/password';

const staffUserId = '11111111-1111-4111-8111-111111111111';
const staffId = '22222222-2222-4222-8222-222222222222';
const haircutId = '33333333-3333-4333-8333-333333333333';
const colorId = '44444444-4444-4444-8444-444444444444';

const passwordHash = await hashPassword('password123');

const sql = `-- Development seed data. Password for staff@example.test is "password123".
-- Do not use these credentials in production.
INSERT OR IGNORE INTO users (id, name, email, password_hash, role, created_at) VALUES
	('${staffUserId}', 'Mika Staff', 'staff@example.test', '${passwordHash}', 'staff', strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO services (id, name, duration_minutes, price_cents, active, created_at) VALUES
	('${haircutId}', 'Haircut', 45, 35000, 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
	('${colorId}', 'Hair Color', 120, 120000, 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO staff (id, user_id, display_name, active) VALUES
	('${staffId}', '${staffUserId}', 'Mika Staff', 1);

INSERT OR IGNORE INTO staff_services (staff_id, service_id) VALUES
	('${staffId}', '${haircutId}'),
	('${staffId}', '${colorId}');
`;

console.log(sql);
