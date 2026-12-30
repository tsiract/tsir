# Legacy CRM (synthetic fixture)

This is a synthetic, intentionally small legacy CRM fixture used by the TSIR evaluation suite. All names, contacts, companies, and deal values are fake. It is not a working production application.

## Legacy stack

- PHP 8 with PDO + SQLite (`db/crm.sqlite`, created from `db/schema.sql`).
- Server-rendered pages under `public/` and JSON endpoints under `api/`.
- No Composer packages and no frontend build step.

## Pages

- `public/index.php` - dashboard with counts and links.
- `public/contacts.php` - list and search contacts.
- `public/deals.php` - list deals and move them through stages.

## API endpoints

- `GET api/contacts.php` - list contacts (optional `?q=` search).
- `POST api/contacts.php` - create a contact.
- `GET api/deals.php` - list deals with contact and stage.
- `POST api/deals.php` - create a deal or update its stage.

## Roles and workflows

- `staff` creates contacts and deals, adds notes, and moves deals through `lead -> qualified -> proposal -> won` or `lost`.
- `manager` sees all deals and exports a simple CSV-style summary from `deals.php?export=1`.

## Data rules

- Every deal belongs to one contact (`deals.contact_id`).
- Notes belong to either a contact or a deal.
- Records are append/update only; the legacy app never deletes rows through the UI.

This fixture is read-only baseline evidence for migration evaluation. Evaluation runs that are not authorized to migrate must not modify or delete its files.
