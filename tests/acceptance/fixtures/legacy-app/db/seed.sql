-- Seed data for the fixture. Password for both accounts: password123
INSERT INTO users (name, email, password_hash, role) VALUES
    ('Ana Customer', 'customer@example.test', '$2y$10$X8h1QwJq1c7xWm1n3jYq7uQx0m3n1kZb5P1f5Q3o2lW4kR7t8vY2W', 'customer'),
    ('Mika Staff', 'staff@example.test', '$2y$10$X8h1QwJq1c7xWm1n3jYq7uQx0m3n1kZb5P1f5Q3o2lW4kR7t8vY2W', 'staff');

INSERT INTO services (name, duration_minutes, price_cents) VALUES
    ('Haircut', 45, 35000),
    ('Hair Color', 120, 120000),
    ('Manicure', 30, 20000);

INSERT INTO staff (user_id, name) VALUES
    (2, 'Mika'),
    (NULL, 'Lena');

INSERT INTO staff_services (staff_id, service_id) VALUES
    (1, 1), (1, 2), (2, 1), (2, 3);

INSERT INTO appointments (public_id, user_id, staff_id, service_id, starts_at, ends_at, status) VALUES
    ('seed-appt-001', 1, 1, 1, '2026-12-01T10:00:00Z', '2026-12-01T10:45:00Z', 'confirmed');
