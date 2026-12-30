# Booking API Contract

Shared contract for all TSIR blueprints. The machine-readable version is `openapi.yaml`.

## Conventions

- Base path: `/api`.
- JSON request and response bodies.
- Timestamps are UTC ISO 8601 with seconds, for example `2026-12-01T10:00:00Z`.
- IDs are UUIDs as strings.
- Auth uses `Authorization: Bearer <token>` for API calls. Tokens are opaque random strings. The server stores only a hash or equivalent.
- Error response shape: `{ "error": "human readable message", "code": "ERROR_CODE" }`.
- Error codes: `VALIDATION_ERROR` (400), `UNAUTHENTICATED` (401), `FORBIDDEN` (403), `NOT_FOUND` (404), `CONFLICT` (409), `INTERNAL_ERROR` (500).

## Models

### User
`{ "id", "name", "email", "role" }` where `role` is `customer` or `staff`.

### Service
`{ "id", "name", "durationMinutes", "priceCents", "active" }`

### Staff
`{ "id", "name", "serviceIds": [] }`

### Booking
`{ "id", "customerId", "serviceId", "staffId", "startsAt", "endsAt", "status", "notes", "createdAt", "updatedAt" }`

`status` is `pending`, `confirmed`, `declined`, or `cancelled`.

## Endpoints

| Method | Path | Auth | Body / query | Success | Errors |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/health` | public | - | 200 `{ "status": "ok" }` | - |
| POST | `/api/auth/register` | public | `{ name, email, password }` | 201 `{ user, token }` | 400, 409 email exists |
| POST | `/api/auth/login` | public | `{ email, password }` | 200 `{ user, token }` | 400, 401 |
| POST | `/api/auth/logout` | bearer | - | 204 | 401 |
| GET | `/api/me` | bearer | - | 200 `{ user }` | 401 |
| GET | `/api/services` | public | `?all=1` for staff includes inactive | 200 `{ services }` | - |
| POST | `/api/services` | staff | `{ name, durationMinutes, priceCents? }` | 201 `{ service }` | 400, 401, 403 |
| PATCH | `/api/services/:id` | staff | `{ name?, durationMinutes?, priceCents?, active? }` | 200 `{ service }` | 400, 401, 403, 404 |
| GET | `/api/staff` | public | - | 200 `{ staff }` | - |
| GET | `/api/staff/me` | staff | - | 200 `{ staff }` for the current staff user | 401, 403, 404 |
| PUT | `/api/staff/me/services` | staff | `{ serviceIds: [] }` | 200 `{ staff }` | 400, 401, 403 |
| GET | `/api/availability` | public | `serviceId, staffId, date=YYYY-MM-DD` | 200 `{ date, serviceId, staffId, slots: [startsAt] }` | 400, 404 |
| POST | `/api/bookings` | customer | `{ serviceId, staffId, startsAt, notes? }` | 201 `{ booking }` | 400, 401, 403, 404, 409 |
| GET | `/api/bookings` | bearer | - | 200 `{ bookings }` (customer: own; staff: all) | 401 |
| GET | `/api/bookings/:id` | bearer | - | 200 `{ booking }` (owner or staff) | 401, 403, 404 |
| PATCH | `/api/bookings/:id/status` | bearer | `{ status }` | 200 `{ booking }` | 400, 401, 403, 404, 409 |

## Validation rules

- `name`: trimmed, 1 to 100 characters.
- `email`: trimmed, lowercase, valid basic email shape with `@` and a dot in the domain, max 254 characters.
- `password`: 8 to 200 characters.
- Service `name`: 1 to 100 characters.
- `durationMinutes`: integer 15 to 480.
- `priceCents`: integer 0 to 10,000,000, default 0.
- Booking `notes`: optional, max 500 characters.
- `startsAt`: UTC ISO timestamp with `Z`, must be in the future at creation.
- Staff can only be assigned to a service through `staff_services`.
- `serviceId`, `staffId`: must exist and be active.

## Business rules

- Registration always creates a `customer`. Staff accounts are created by seeded data or an operator action.
- A booking starts as `pending`.
- Only staff can change `pending` to `confirmed` or `declined`.
- Only the owning customer can change `pending` or `confirmed` to `cancelled`.
- A customer can cancel only when `startsAt` is more than 24 hours in the future.
- A staff member cannot have two overlapping `pending` or `confirmed` bookings.
- Slots are generated in UTC for the requested date from 09:00 to 17:00 in 30-minute steps. A slot is excluded when the service does not fit before 17:00 or when it overlaps an existing `pending` or `confirmed` booking for that staff member.
- Customers can read only their own bookings. Staff can read all.
- Availability is public.

## Database mapping

SQLite (initial) and PostgreSQL use the same logical tables:

- `users`: `id TEXT PRIMARY KEY, name TEXT, email TEXT UNIQUE, password_hash TEXT, role TEXT CHECK (...), created_at TEXT`
- `sessions`: `token_hash TEXT PRIMARY KEY, user_id TEXT, expires_at TEXT`
- `services`: `id TEXT PRIMARY KEY, name TEXT, duration_minutes INTEGER, price_cents INTEGER, active INTEGER (PostgreSQL: SMALLINT or BOOLEAN), created_at TEXT`
- `staff`: `id TEXT PRIMARY KEY, user_id TEXT UNIQUE REFERENCES users(id), display_name TEXT, active INTEGER`
- `staff_services`: `staff_id TEXT, service_id TEXT, PRIMARY KEY (staff_id, service_id)`
- `appointments`: `id TEXT PRIMARY KEY, customer_id TEXT, staff_id TEXT, service_id TEXT, starts_at TEXT (PostgreSQL: TIMESTAMPTZ), ends_at TEXT, status TEXT CHECK (...), notes TEXT, created_at TEXT, updated_at TEXT`

PostgreSQL considerations:

- Timestamps map to `TIMESTAMPTZ`.
- Booleans map to `BOOLEAN` or stay `SMALLINT`; the migration utility documents the mapping it uses.
- `TEXT` primary keys preserve UUIDs without sequence rewrites.
- The application layer treats SQLite and PostgreSQL dates as UTC strings.
- SQL differences stay inside the database adapter. Business logic never embeds engine-specific SQL.
