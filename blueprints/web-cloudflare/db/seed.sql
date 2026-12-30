-- Development seed data. Password for staff@example.test is "password123".
-- Do not use these credentials in production.
INSERT OR IGNORE INTO users (id, name, email, password_hash, role, created_at) VALUES
	('11111111-1111-4111-8111-111111111111', 'Mika Staff', 'staff@example.test', 'pbkdf2$100000$BYt5D0ZNrx4HwZ8GzaSCXw$Xkc2_Qm-KD2NqvjRpnV1oBUfMWLRoLa-7sIGbARFoNE', 'staff', strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO services (id, name, duration_minutes, price_cents, active, created_at) VALUES
	('33333333-3333-4333-8333-333333333333', 'Haircut', 45, 35000, 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
	('44444444-4444-4444-8444-444444444444', 'Hair Color', 120, 120000, 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

INSERT OR IGNORE INTO staff (id, user_id, display_name, active) VALUES
	('22222222-2222-4222-8222-222222222222', '11111111-1111-4111-8111-111111111111', 'Mika Staff', 1);

INSERT OR IGNORE INTO staff_services (staff_id, service_id) VALUES
	('22222222-2222-4222-8222-222222222222', '33333333-3333-4333-8333-333333333333'),
	('22222222-2222-4222-8222-222222222222', '44444444-4444-4444-8444-444444444444');

