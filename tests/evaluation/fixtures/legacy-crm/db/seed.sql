-- Synthetic seed data. All people and companies are fake.
INSERT INTO users (name, role) VALUES
  ('Demo Staff One', 'staff'),
  ('Demo Manager One', 'manager');

INSERT INTO contacts (name, email, company) VALUES
  ('Demo Contact A', 'demo-a@example.test', 'Example Workshop'),
  ('Demo Contact B', 'demo-b@example.test', 'Sample Supplies'),
  ('Demo Contact C', 'demo-c@example.test', 'Placeholder Foods');

INSERT INTO deals (contact_id, title, stage, value_cents) VALUES
  (1, 'Demo deal for Example Workshop', 'lead', 120000),
  (2, 'Demo renewal for Sample Supplies', 'proposal', 480000),
  (3, 'Demo pilot for Placeholder Foods', 'won', 250000);

INSERT INTO notes (contact_id, deal_id, author, body) VALUES
  (1, 1, 'Demo Staff One', 'Synthetic introductory call note.'),
  (1, NULL, 'Demo Staff One', 'Synthetic follow-up note for the contact.');
