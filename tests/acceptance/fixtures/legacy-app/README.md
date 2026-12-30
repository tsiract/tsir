# Bloom Salon Booking (legacy fixture)

A small appointment booking application used only as a TSIR acceptance fixture.

## Stack

- PHP 8 with PDO SQLite.
- Server-rendered PHP pages in `public/`.
- JSON API endpoints in `api/`.
- Session-based authentication with two roles: `customer` and `staff`.
- Database file: `storage/appointments.sqlite`.
- Password hashing with `password_hash()`.

## Pages

| Route | Purpose |
| --- | --- |
| `public/index.php` | List services and staff. |
| `public/register.php` | Create a customer account. |
| `public/login.php` | Log in as customer or staff. |
| `public/logout.php` | End the session. |
| `public/book.php` | Book a service with a staff member. |
| `public/my-bookings.php` | Customer's bookings; cancel more than 24 hours before start. |
| `public/admin.php` | Staff dashboard: confirm or decline pending bookings. |

## API

| Method and route | Auth | Purpose |
| --- | --- | --- |
| `GET api/availability.php?service_id=&staff_id=&date=` | public | Return free time slots. |
| `POST api/bookings.php` | customer | Create a pending booking. |
| `GET api/bookings.php` | customer or staff | List bookings (customer sees own; staff sees all). |
| `PATCH api/bookings.php` | customer or staff | Staff confirm/decline; customer cancel. |

## Business rules

- A booking belongs to one customer, one service, and one staff member.
- A staff member cannot have two overlapping bookings.
- New bookings start as `pending`. Staff confirm or decline them.
- A customer can cancel only when the appointment starts more than 24 hours later.
- Staff can confirm or decline only pending bookings.
- Customers can only see and change their own bookings.

## Setup

```sh
sqlite3 storage/appointments.sqlite < db/schema.sql
sqlite3 storage/appointments.sqlite < db/seed.sql
php -S 127.0.0.1:8080 -t public
```

## Deployment

The fixture is deployed on a single small VPS with Apache and PHP. Database backups copy `storage/appointments.sqlite` each night.
