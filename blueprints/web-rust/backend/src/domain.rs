use crate::errors::AppError;
use crate::models::{BookingStatus, ServicePatch};
use chrono::{DateTime, Duration, NaiveDate, Utc};
use serde_json::Value;

pub const SLOT_START_MINUTES: i64 = 9 * 60;
pub const SLOT_END_MINUTES: i64 = 17 * 60;
pub const SLOT_STEP_MINUTES: i64 = 30;

#[derive(Debug)]
pub struct RegisterInput {
    pub name: String,
    pub email: String,
    pub password: String,
}

#[derive(Debug)]
pub struct LoginInput {
    pub email: String,
    pub password: String,
}

#[derive(Debug)]
pub struct ServiceInput {
    pub name: String,
    pub duration_minutes: i64,
    pub price_cents: i64,
}

#[derive(Debug)]
pub struct BookingInput {
    pub service_id: String,
    pub staff_id: String,
    pub starts_at: String,
    pub notes: String,
}

pub fn now_iso(value: DateTime<Utc>) -> String {
    value.format("%Y-%m-%dT%H:%M:%SZ").to_string()
}

/// Accepts only canonical UTC timestamps with seconds, e.g. 2026-12-01T10:00:00Z.
pub fn parse_utc_seconds(value: &str) -> Option<DateTime<Utc>> {
    let parsed = DateTime::parse_from_rfc3339(value)
        .ok()?
        .with_timezone(&Utc);
    if now_iso(parsed) == value {
        Some(parsed)
    } else {
        None
    }
}

pub fn object(value: &Value) -> Result<&serde_json::Map<String, Value>, AppError> {
    value
        .as_object()
        .ok_or_else(|| AppError::validation("Body must be a JSON object"))
}

fn required_string(
    body: &serde_json::Map<String, Value>,
    field: &str,
    min: usize,
    max: usize,
) -> Result<String, AppError> {
    let raw = body
        .get(field)
        .and_then(Value::as_str)
        .ok_or_else(|| AppError::validation(format!("{field} must be a string")))?;
    let trimmed = raw.trim();
    if trimmed.len() < min || trimmed.len() > max {
        return Err(AppError::validation(format!(
            "{field} must be between {min} and {max} characters"
        )));
    }
    Ok(trimmed.to_string())
}

fn required_integer(
    body: &serde_json::Map<String, Value>,
    field: &str,
    min: i64,
    max: i64,
) -> Result<i64, AppError> {
    let value = body
        .get(field)
        .and_then(Value::as_i64)
        .ok_or_else(|| AppError::validation(format!("{field} must be an integer")))?;
    if value < min || value > max {
        return Err(AppError::validation(format!(
            "{field} must be between {min} and {max}"
        )));
    }
    Ok(value)
}

pub fn normalize_email(value: &str) -> String {
    value.trim().to_lowercase()
}

pub fn is_valid_email(value: &str) -> bool {
    if value.len() < 3 || value.len() > 254 || value.chars().any(char::is_whitespace) {
        return false;
    }
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    !local.is_empty()
        && !domain.contains('@')
        && domain.contains('.')
        && !domain.starts_with('.')
        && !domain.ends_with('.')
}

pub fn parse_register_input(body: &Value) -> Result<RegisterInput, AppError> {
    let map = object(body)?;
    let name = required_string(map, "name", 1, 100)?;
    let email_raw = map
        .get("email")
        .and_then(Value::as_str)
        .ok_or_else(|| AppError::validation("email must be a string"))?;
    let email = normalize_email(email_raw);
    if !is_valid_email(&email) {
        return Err(AppError::validation("email must be a valid email address"));
    }
    let password = map
        .get("password")
        .and_then(Value::as_str)
        .ok_or_else(|| AppError::validation("password must be a string"))?;
    if password.len() < 8 || password.len() > 200 {
        return Err(AppError::validation(
            "password must be between 8 and 200 characters",
        ));
    }
    Ok(RegisterInput {
        name,
        email,
        password: password.to_string(),
    })
}

pub fn parse_login_input(body: &Value) -> Result<LoginInput, AppError> {
    let map = object(body)?;
    let email_raw = map.get("email").and_then(Value::as_str);
    let password = map.get("password").and_then(Value::as_str);
    let (Some(email_raw), Some(password)) = (email_raw, password) else {
        return Err(AppError::validation("email and password are required"));
    };
    let email = normalize_email(email_raw);
    if !is_valid_email(&email) || password.is_empty() {
        return Err(AppError::validation("email and password are required"));
    }
    Ok(LoginInput {
        email,
        password: password.to_string(),
    })
}

pub fn parse_service_input(body: &Value) -> Result<ServiceInput, AppError> {
    let map = object(body)?;
    let name = required_string(map, "name", 1, 100)?;
    let duration_minutes = required_integer(map, "durationMinutes", 15, 480)?;
    let price_cents = match map.get("priceCents") {
        None | Some(Value::Null) => 0,
        Some(_) => required_integer(map, "priceCents", 0, 10_000_000)?,
    };
    Ok(ServiceInput {
        name,
        duration_minutes,
        price_cents,
    })
}

pub fn parse_service_patch(body: &Value) -> Result<ServicePatch, AppError> {
    let map = object(body)?;
    let mut patch = ServicePatch::default();
    if map.contains_key("name") {
        patch.name = Some(required_string(map, "name", 1, 100)?);
    }
    if map.contains_key("durationMinutes") {
        patch.duration_minutes = Some(required_integer(map, "durationMinutes", 15, 480)?);
    }
    if map.contains_key("priceCents") {
        patch.price_cents = Some(required_integer(map, "priceCents", 0, 10_000_000)?);
    }
    if let Some(active) = map.get("active") {
        let active = active
            .as_bool()
            .ok_or_else(|| AppError::validation("active must be a boolean"))?;
        patch.active = Some(active);
    }
    if patch.name.is_none()
        && patch.duration_minutes.is_none()
        && patch.price_cents.is_none()
        && patch.active.is_none()
    {
        return Err(AppError::validation("Provide at least one field to update"));
    }
    Ok(patch)
}

pub fn parse_service_ids(body: &Value) -> Result<Vec<String>, AppError> {
    let map = object(body)?;
    let array = map
        .get("serviceIds")
        .and_then(Value::as_array)
        .ok_or_else(|| AppError::validation("serviceIds must be an array of service IDs"))?;
    let mut ids: Vec<String> = Vec::new();
    for value in array {
        let Some(id) = value.as_str() else {
            return Err(AppError::validation(
                "Each service ID must be a non-empty string",
            ));
        };
        if id.is_empty() || id.len() > 100 {
            return Err(AppError::validation(
                "Each service ID must be a non-empty string",
            ));
        }
        if !ids.iter().any(|existing| existing == id) {
            ids.push(id.to_string());
        }
    }
    Ok(ids)
}

pub fn parse_booking_input(body: &Value) -> Result<BookingInput, AppError> {
    let map = object(body)?;
    let service_id = required_string(map, "serviceId", 1, 100)?;
    let staff_id = required_string(map, "staffId", 1, 100)?;
    let starts_at = map.get("startsAt").and_then(Value::as_str).ok_or_else(|| {
        AppError::validation("startsAt must be a UTC timestamp such as 2026-12-01T10:00:00Z")
    })?;
    if parse_utc_seconds(starts_at).is_none() {
        return Err(AppError::validation(
            "startsAt must be a UTC timestamp such as 2026-12-01T10:00:00Z",
        ));
    }
    let notes = match map.get("notes") {
        None | Some(Value::Null) => String::new(),
        Some(Value::String(value)) => {
            let trimmed = value.trim();
            if trimmed.chars().count() > 500 {
                return Err(AppError::validation(
                    "notes must be 500 characters or fewer",
                ));
            }
            trimmed.to_string()
        }
        Some(_) => return Err(AppError::validation("notes must be a string")),
    };
    Ok(BookingInput {
        service_id,
        staff_id,
        starts_at: starts_at.to_string(),
        notes,
    })
}

pub fn parse_date_only(value: &str) -> Option<String> {
    if value.len() != 10 {
        return None;
    }
    let date = NaiveDate::parse_from_str(value, "%Y-%m-%d").ok()?;
    if date.format("%Y-%m-%d").to_string() == value {
        Some(value.to_string())
    } else {
        None
    }
}

pub fn day_bounds_utc(date: &str) -> Option<(DateTime<Utc>, DateTime<Utc>)> {
    let day = NaiveDate::parse_from_str(date, "%Y-%m-%d").ok()?;
    let start = day.and_hms_opt(0, 0, 0)?.and_utc();
    Some((start, start + Duration::days(1)))
}

pub fn is_bookable_start(starts_at: DateTime<Utc>, duration_minutes: i64) -> bool {
    use chrono::Timelike;
    if starts_at.second() != 0 || starts_at.nanosecond() != 0 {
        return false;
    }
    let minutes = i64::from(starts_at.hour()) * 60 + i64::from(starts_at.minute());
    if minutes < SLOT_START_MINUTES || minutes + duration_minutes > SLOT_END_MINUTES {
        return false;
    }
    (minutes - SLOT_START_MINUTES) % SLOT_STEP_MINUTES == 0
}

pub fn generate_slots(
    date: &str,
    duration_minutes: i64,
    busy: &[(DateTime<Utc>, DateTime<Utc>)],
) -> Vec<String> {
    let Ok(day) = NaiveDate::parse_from_str(date, "%Y-%m-%d") else {
        return Vec::new();
    };
    let Some(day_start) = day.and_hms_opt(0, 0, 0).map(|naive| naive.and_utc()) else {
        return Vec::new();
    };
    let mut slots = Vec::new();
    let mut offset = SLOT_START_MINUTES;
    while offset + duration_minutes <= SLOT_END_MINUTES {
        let start = day_start + Duration::minutes(offset);
        let end = start + Duration::minutes(duration_minutes);
        let overlaps = busy
            .iter()
            .any(|(busy_start, busy_end)| start < *busy_end && end > *busy_start);
        if !overlaps {
            slots.push(now_iso(start));
        }
        offset += SLOT_STEP_MINUTES;
    }
    slots
}

pub fn can_customer_cancel(
    status: BookingStatus,
    starts_at: DateTime<Utc>,
    now: DateTime<Utc>,
) -> bool {
    status.is_active() && starts_at.signed_duration_since(now) > Duration::hours(24)
}

pub fn booking_ends_at(starts_at: DateTime<Utc>, duration_minutes: i64) -> String {
    now_iso(starts_at + Duration::minutes(duration_minutes))
}
