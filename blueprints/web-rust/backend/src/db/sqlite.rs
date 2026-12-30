use super::BookingStore;
use crate::domain::now_iso;
use crate::errors::AppError;
use crate::models::{
    Booking, BookingStatus, NewBooking, NewService, NewUser, Role, Service, ServicePatch, Session,
    Staff, User,
};
use chrono::Utc;
use rusqlite::{params, Connection, OptionalExtension, Row};
use std::path::Path;
use std::sync::Mutex;

const MIGRATION_0001: &str = include_str!("../../migrations/0001_init.sql");
const MIGRATION_VERSION: &str = "0001_init";

pub const SEED_STAFF_EMAIL: &str = "staff@example.test";
pub const SEED_STAFF_PASSWORD: &str = "password123";
const SEED_STAFF_USER_ID: &str = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa";
const SEED_STAFF_ID: &str = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb";
const SEED_SERVICE_IDS: [&str; 3] = [
    "11111111-1111-4111-8111-111111111111",
    "22222222-2222-4222-8222-222222222222",
    "33333333-3333-4333-8333-333333333333",
];

pub struct SqliteStore {
    conn: Mutex<Connection>,
}

impl SqliteStore {
    pub fn open(path: impl AsRef<Path>) -> Result<Self, AppError> {
        let path = path.as_ref();
        if let Some(parent) = path.parent() {
            if !parent.as_os_str().is_empty() {
                std::fs::create_dir_all(parent).map_err(|error| {
                    AppError::internal(format!("cannot create data dir: {error}"))
                })?;
            }
        }
        let mut conn = Connection::open(path)
            .map_err(|error| AppError::internal(format!("cannot open database: {error}")))?;
        conn.execute_batch("PRAGMA foreign_keys = ON; PRAGMA journal_mode = WAL;")
            .map_err(db_err)?;
        run_migrations(&mut conn)?;
        Ok(Self {
            conn: Mutex::new(conn),
        })
    }

    pub fn open_in_memory() -> Result<Self, AppError> {
        let mut conn = Connection::open_in_memory()
            .map_err(|error| AppError::internal(format!("cannot open database: {error}")))?;
        conn.execute_batch("PRAGMA foreign_keys = ON;")
            .map_err(db_err)?;
        run_migrations(&mut conn)?;
        Ok(Self {
            conn: Mutex::new(conn),
        })
    }

    fn lock(&self) -> Result<std::sync::MutexGuard<'_, Connection>, AppError> {
        self.conn
            .lock()
            .map_err(|_| AppError::internal("database lock poisoned"))
    }

    /// Operator action: promote an existing user to staff and assign services.
    pub fn promote_to_staff(
        &self,
        user_id: &str,
        display_name: &str,
        service_ids: &[String],
    ) -> Result<String, AppError> {
        let mut conn = self.lock()?;
        let transaction = conn.transaction().map_err(db_err)?;
        let updated = transaction
            .execute(
                "UPDATE users SET role = 'staff' WHERE id = ?1",
                params![user_id],
            )
            .map_err(db_err)?;
        if updated == 0 {
            return Err(AppError::not_found("User not found"));
        }
        let staff_id = uuid::Uuid::new_v4().to_string();
        transaction
            .execute(
                "INSERT INTO staff (id, user_id, display_name, active) VALUES (?1, ?2, ?3, 1)",
                params![staff_id, user_id, display_name],
            )
            .map_err(db_err)?;
        for service_id in service_ids {
            transaction
                .execute(
                    "INSERT OR IGNORE INTO staff_services (staff_id, service_id) VALUES (?1, ?2)",
                    params![staff_id, service_id],
                )
                .map_err(db_err)?;
        }
        transaction.commit().map_err(db_err)?;
        Ok(staff_id)
    }

    /// Development seed. Fixed IDs make repeated runs idempotent.
    pub fn seed_development(&self, password_hash: &str) -> Result<(), AppError> {
        let conn = self.lock()?;
        let now = now_iso(Utc::now());
        conn.execute(
            "INSERT OR IGNORE INTO users (id, name, email, password_hash, role, created_at)
             VALUES (?1, 'Alex Morgan', ?2, ?3, 'staff', ?4)",
            params![SEED_STAFF_USER_ID, SEED_STAFF_EMAIL, password_hash, now],
        )
        .map_err(db_err)?;
        conn.execute(
            "INSERT OR IGNORE INTO staff (id, user_id, display_name, active)
             VALUES (?1, ?2, 'Alex Morgan', 1)",
            params![SEED_STAFF_ID, SEED_STAFF_USER_ID],
        )
        .map_err(db_err)?;
        let services = [
            (SEED_SERVICE_IDS[0], "Initial Consultation", 60, 12_000),
            (SEED_SERVICE_IDS[1], "Follow-up Session", 30, 6_000),
            (SEED_SERVICE_IDS[2], "Strategy Workshop", 120, 24_000),
        ];
        for (id, name, duration, price) in services {
            conn.execute(
                "INSERT OR IGNORE INTO services (id, name, duration_minutes, price_cents, active, created_at)
                 VALUES (?1, ?2, ?3, ?4, 1, ?5)",
                params![id, name, duration, price, now],
            )
            .map_err(db_err)?;
            conn.execute(
                "INSERT OR IGNORE INTO staff_services (staff_id, service_id) VALUES (?1, ?2)",
                params![SEED_STAFF_ID, id],
            )
            .map_err(db_err)?;
        }
        Ok(())
    }
}

fn run_migrations(conn: &mut Connection) -> Result<(), AppError> {
    conn.execute_batch(
        "CREATE TABLE IF NOT EXISTS schema_migrations (
            version TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL
        );",
    )
    .map_err(db_err)?;
    let applied: Option<String> = conn
        .query_row(
            "SELECT version FROM schema_migrations WHERE version = ?1",
            params![MIGRATION_VERSION],
            |row| row.get(0),
        )
        .optional()
        .map_err(db_err)?;
    if applied.is_none() {
        let transaction = conn.transaction().map_err(db_err)?;
        transaction.execute_batch(MIGRATION_0001).map_err(db_err)?;
        transaction
            .execute(
                "INSERT INTO schema_migrations (version, applied_at) VALUES (?1, ?2)",
                params![MIGRATION_VERSION, now_iso(Utc::now())],
            )
            .map_err(db_err)?;
        transaction.commit().map_err(db_err)?;
    }
    Ok(())
}

fn db_err(error: rusqlite::Error) -> AppError {
    if let rusqlite::Error::SqliteFailure(code, _) = &error {
        if code.extended_code == 2067 || code.extended_code == 1555 {
            return AppError::conflict("Resource already exists");
        }
    }
    AppError::internal(format!("database error: {error}"))
}

fn map_user(row: &Row<'_>) -> rusqlite::Result<User> {
    let role: String = row.get("role")?;
    Ok(User {
        id: row.get("id")?,
        name: row.get("name")?,
        email: row.get("email")?,
        role: Role::parse(&role).unwrap_or(Role::Customer),
        password_hash: row.get("password_hash")?,
        created_at: row.get("created_at")?,
    })
}

fn map_service(row: &Row<'_>) -> rusqlite::Result<Service> {
    Ok(Service {
        id: row.get("id")?,
        name: row.get("name")?,
        duration_minutes: row.get("duration_minutes")?,
        price_cents: row.get("price_cents")?,
        active: row.get::<_, i64>("active")? != 0,
        created_at: row.get("created_at")?,
    })
}

fn map_staff(row: &Row<'_>) -> rusqlite::Result<Staff> {
    Ok(Staff {
        id: row.get("id")?,
        user_id: row.get("user_id")?,
        name: row.get("display_name")?,
        active: row.get::<_, i64>("active")? != 0,
    })
}

fn map_booking(row: &Row<'_>) -> rusqlite::Result<Booking> {
    let status: String = row.get("status")?;
    Ok(Booking {
        id: row.get("id")?,
        customer_id: row.get("customer_id")?,
        service_id: row.get("service_id")?,
        staff_id: row.get("staff_id")?,
        starts_at: row.get("starts_at")?,
        ends_at: row.get("ends_at")?,
        status: BookingStatus::parse(&status).unwrap_or(BookingStatus::Pending),
        notes: row.get("notes")?,
        created_at: row.get("created_at")?,
        updated_at: row.get("updated_at")?,
    })
}

impl BookingStore for SqliteStore {
    fn create_user(&self, input: NewUser) -> Result<User, AppError> {
        let conn = self.lock()?;
        conn.execute(
            "INSERT INTO users (id, name, email, password_hash, role, created_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
            params![
                input.id,
                input.name,
                input.email,
                input.password_hash,
                input.role.as_str(),
                input.created_at
            ],
        )
        .map_err(db_err)?;
        Ok(User {
            id: input.id,
            name: input.name,
            email: input.email,
            role: input.role,
            password_hash: input.password_hash,
            created_at: input.created_at,
        })
    }

    fn find_user_by_email(&self, email: &str) -> Result<Option<User>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT id, name, email, role, password_hash, created_at FROM users WHERE email = ?1",
            params![email],
            map_user,
        )
        .optional()
        .map_err(db_err)
    }

    fn find_user_by_id(&self, id: &str) -> Result<Option<User>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT id, name, email, role, password_hash, created_at FROM users WHERE id = ?1",
            params![id],
            map_user,
        )
        .optional()
        .map_err(db_err)
    }

    fn create_session(&self, session: Session) -> Result<(), AppError> {
        let conn = self.lock()?;
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?1, ?2, ?3)",
            params![session.token_hash, session.user_id, session.expires_at],
        )
        .map_err(db_err)?;
        Ok(())
    }

    fn find_session(&self, token_hash: &str) -> Result<Option<Session>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT token_hash, user_id, expires_at FROM sessions WHERE token_hash = ?1",
            params![token_hash],
            |row| {
                Ok(Session {
                    token_hash: row.get("token_hash")?,
                    user_id: row.get("user_id")?,
                    expires_at: row.get("expires_at")?,
                })
            },
        )
        .optional()
        .map_err(db_err)
    }

    fn delete_session(&self, token_hash: &str) -> Result<(), AppError> {
        let conn = self.lock()?;
        conn.execute(
            "DELETE FROM sessions WHERE token_hash = ?1",
            params![token_hash],
        )
        .map_err(db_err)?;
        Ok(())
    }

    fn delete_expired_sessions(&self, now_iso: &str) -> Result<(), AppError> {
        let conn = self.lock()?;
        conn.execute(
            "DELETE FROM sessions WHERE expires_at <= ?1",
            params![now_iso],
        )
        .map_err(db_err)?;
        Ok(())
    }

    fn list_services(&self, include_inactive: bool) -> Result<Vec<Service>, AppError> {
        let conn = self.lock()?;
        let sql = if include_inactive {
            "SELECT id, name, duration_minutes, price_cents, active, created_at
             FROM services ORDER BY name ASC"
        } else {
            "SELECT id, name, duration_minutes, price_cents, active, created_at
             FROM services WHERE active = 1 ORDER BY name ASC"
        };
        let mut statement = conn.prepare(sql).map_err(db_err)?;
        let rows = statement
            .query_map([], map_service)
            .map_err(db_err)?
            .collect::<rusqlite::Result<Vec<_>>>()
            .map_err(db_err)?;
        Ok(rows)
    }

    fn find_service(&self, id: &str) -> Result<Option<Service>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT id, name, duration_minutes, price_cents, active, created_at
             FROM services WHERE id = ?1",
            params![id],
            map_service,
        )
        .optional()
        .map_err(db_err)
    }

    fn create_service(&self, input: NewService) -> Result<Service, AppError> {
        let conn = self.lock()?;
        conn.execute(
            "INSERT INTO services (id, name, duration_minutes, price_cents, active, created_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
            params![
                input.id,
                input.name,
                input.duration_minutes,
                input.price_cents,
                if input.active { 1 } else { 0 },
                input.created_at
            ],
        )
        .map_err(db_err)?;
        Ok(Service {
            id: input.id,
            name: input.name,
            duration_minutes: input.duration_minutes,
            price_cents: input.price_cents,
            active: input.active,
            created_at: input.created_at,
        })
    }

    fn update_service(&self, id: &str, patch: ServicePatch) -> Result<Option<Service>, AppError> {
        let conn = self.lock()?;
        let existing: Option<Service> = conn
            .query_row(
                "SELECT id, name, duration_minutes, price_cents, active, created_at
                 FROM services WHERE id = ?1",
                params![id],
                map_service,
            )
            .optional()
            .map_err(db_err)?;
        let Some(mut service) = existing else {
            return Ok(None);
        };
        if let Some(name) = patch.name {
            service.name = name;
        }
        if let Some(duration) = patch.duration_minutes {
            service.duration_minutes = duration;
        }
        if let Some(price) = patch.price_cents {
            service.price_cents = price;
        }
        if let Some(active) = patch.active {
            service.active = active;
        }
        conn.execute(
            "UPDATE services
             SET name = ?1, duration_minutes = ?2, price_cents = ?3, active = ?4
             WHERE id = ?5",
            params![
                service.name,
                service.duration_minutes,
                service.price_cents,
                if service.active { 1 } else { 0 },
                service.id
            ],
        )
        .map_err(db_err)?;
        Ok(Some(service))
    }

    fn list_staff(&self) -> Result<Vec<Staff>, AppError> {
        let conn = self.lock()?;
        let mut statement = conn
            .prepare("SELECT id, user_id, display_name, active FROM staff WHERE active = 1 ORDER BY display_name ASC")
            .map_err(db_err)?;
        let rows = statement
            .query_map([], map_staff)
            .map_err(db_err)?
            .collect::<rusqlite::Result<Vec<_>>>()
            .map_err(db_err)?;
        Ok(rows)
    }

    fn find_staff_by_id(&self, id: &str) -> Result<Option<Staff>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT id, user_id, display_name, active FROM staff WHERE id = ?1",
            params![id],
            map_staff,
        )
        .optional()
        .map_err(db_err)
    }

    fn find_staff_by_user_id(&self, user_id: &str) -> Result<Option<Staff>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT id, user_id, display_name, active FROM staff WHERE user_id = ?1",
            params![user_id],
            map_staff,
        )
        .optional()
        .map_err(db_err)
    }

    fn get_staff_service_ids(&self, staff_id: &str) -> Result<Vec<String>, AppError> {
        let conn = self.lock()?;
        let mut statement = conn
            .prepare(
                "SELECT service_id FROM staff_services WHERE staff_id = ?1 ORDER BY service_id ASC",
            )
            .map_err(db_err)?;
        let rows = statement
            .query_map(params![staff_id], |row| row.get(0))
            .map_err(db_err)?
            .collect::<rusqlite::Result<Vec<String>>>()
            .map_err(db_err)?;
        Ok(rows)
    }

    fn set_staff_services(&self, staff_id: &str, service_ids: &[String]) -> Result<(), AppError> {
        let mut conn = self.lock()?;
        let transaction = conn.transaction().map_err(db_err)?;
        transaction
            .execute(
                "DELETE FROM staff_services WHERE staff_id = ?1",
                params![staff_id],
            )
            .map_err(db_err)?;
        for service_id in service_ids {
            transaction
                .execute(
                    "INSERT OR IGNORE INTO staff_services (staff_id, service_id) VALUES (?1, ?2)",
                    params![staff_id, service_id],
                )
                .map_err(db_err)?;
        }
        transaction.commit().map_err(db_err)?;
        Ok(())
    }

    fn list_bookings(&self, customer_id: Option<&str>) -> Result<Vec<Booking>, AppError> {
        let conn = self.lock()?;
        let mut bookings = Vec::new();
        if let Some(customer_id) = customer_id {
            let mut statement = conn
                .prepare(
                    "SELECT id, customer_id, service_id, staff_id, starts_at, ends_at, status,
                            notes, created_at, updated_at
                     FROM appointments WHERE customer_id = ?1 ORDER BY starts_at ASC, id ASC",
                )
                .map_err(db_err)?;
            let rows = statement
                .query_map(params![customer_id], map_booking)
                .map_err(db_err)?;
            for row in rows {
                bookings.push(row.map_err(db_err)?);
            }
        } else {
            let mut statement = conn
                .prepare(
                    "SELECT id, customer_id, service_id, staff_id, starts_at, ends_at, status,
                            notes, created_at, updated_at
                     FROM appointments ORDER BY starts_at ASC, id ASC",
                )
                .map_err(db_err)?;
            let rows = statement.query_map([], map_booking).map_err(db_err)?;
            for row in rows {
                bookings.push(row.map_err(db_err)?);
            }
        }
        Ok(bookings)
    }

    fn find_booking(&self, id: &str) -> Result<Option<Booking>, AppError> {
        let conn = self.lock()?;
        conn.query_row(
            "SELECT id, customer_id, service_id, staff_id, starts_at, ends_at, status,
                    notes, created_at, updated_at
             FROM appointments WHERE id = ?1",
            params![id],
            map_booking,
        )
        .optional()
        .map_err(db_err)
    }

    fn list_busy_bookings(
        &self,
        staff_id: &str,
        from_iso: &str,
        to_iso: &str,
    ) -> Result<Vec<Booking>, AppError> {
        let conn = self.lock()?;
        let mut statement = conn
            .prepare(
                "SELECT id, customer_id, service_id, staff_id, starts_at, ends_at, status,
                        notes, created_at, updated_at
                 FROM appointments
                 WHERE staff_id = ?1 AND status IN ('pending', 'confirmed')
                   AND starts_at < ?3 AND ends_at > ?2
                 ORDER BY starts_at ASC",
            )
            .map_err(db_err)?;
        let rows = statement
            .query_map(params![staff_id, from_iso, to_iso], map_booking)
            .map_err(db_err)?;
        let bookings = rows.collect::<rusqlite::Result<Vec<_>>>().map_err(db_err)?;
        Ok(bookings)
    }

    fn create_booking_if_available(&self, input: NewBooking) -> Result<Option<Booking>, AppError> {
        // One INSERT ... SELECT ... WHERE NOT EXISTS statement is atomic in SQLite:
        // the overlap check and the write happen under the same write lock, so
        // concurrent requests cannot double-book a slot.
        let conn = self.lock()?;
        let inserted = conn
            .execute(
                "INSERT INTO appointments (id, customer_id, staff_id, service_id, starts_at, ends_at,
                                           status, notes, created_at, updated_at)
                 SELECT ?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10
                 WHERE NOT EXISTS (
                     SELECT 1 FROM appointments
                     WHERE staff_id = ?3 AND status IN ('pending', 'confirmed')
                       AND starts_at < ?6 AND ends_at > ?5
                 )",
                params![
                    input.id,
                    input.customer_id,
                    input.staff_id,
                    input.service_id,
                    input.starts_at,
                    input.ends_at,
                    input.status.as_str(),
                    input.notes,
                    input.created_at,
                    input.updated_at
                ],
            )
            .map_err(db_err)?;
        if inserted == 0 {
            return Ok(None);
        }
        Ok(Some(Booking {
            id: input.id,
            customer_id: input.customer_id,
            service_id: input.service_id,
            staff_id: input.staff_id,
            starts_at: input.starts_at,
            ends_at: input.ends_at,
            status: input.status,
            notes: input.notes,
            created_at: input.created_at,
            updated_at: input.updated_at,
        }))
    }

    fn update_booking_status(
        &self,
        id: &str,
        status: BookingStatus,
        updated_at: &str,
    ) -> Result<Option<Booking>, AppError> {
        let conn = self.lock()?;
        let updated = conn
            .execute(
                "UPDATE appointments SET status = ?1, updated_at = ?2 WHERE id = ?3",
                params![status.as_str(), updated_at, id],
            )
            .map_err(db_err)?;
        if updated == 0 {
            return Ok(None);
        }
        conn.query_row(
            "SELECT id, customer_id, service_id, staff_id, starts_at, ends_at, status,
                    notes, created_at, updated_at
             FROM appointments WHERE id = ?1",
            params![id],
            map_booking,
        )
        .optional()
        .map_err(db_err)
    }
}
