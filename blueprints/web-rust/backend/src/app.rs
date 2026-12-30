use crate::clock::Clock;
use crate::db::BookingStore;
use crate::domain::{
    booking_ends_at, can_customer_cancel, day_bounds_utc, generate_slots, now_iso,
    parse_booking_input, parse_date_only, parse_login_input, parse_register_input,
    parse_service_ids, parse_service_input, parse_service_patch, parse_utc_seconds, BookingInput,
    ServiceInput, SLOT_END_MINUTES, SLOT_START_MINUTES, SLOT_STEP_MINUTES,
};
use crate::errors::AppError;
use crate::models::{
    Booking, BookingStatus, NewBooking, NewService, NewUser, Role, ServicePatch, Session,
    StaffWithServices, User,
};
use crate::password::{generate_token, hash_password, sha256_hex, verify_password};
use axum::extract::rejection::JsonRejection;
use axum::extract::{Path, Query, State};
use axum::http::{HeaderMap, StatusCode};
use axum::response::{IntoResponse, Response};
use axum::routing::{get, patch, post, put};
use axum::{Json, Router};
use chrono::{DateTime, Duration, Timelike, Utc};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::Semaphore;
use tower_http::services::ServeDir;

const DEFAULT_SESSION_TTL_HOURS: i64 = 168;
const QUERY_PAGE_SIZE: usize = 100;

#[derive(Clone)]
pub struct AppState {
    pub store: Arc<dyn BookingStore>,
    pub clock: Arc<dyn Clock>,
    pub session_ttl_hours: i64,
    pub db_slots: Arc<Semaphore>,
}

impl AppState {
    pub fn new(store: Arc<dyn BookingStore>, clock: Arc<dyn Clock>) -> Self {
        Self {
            store,
            clock,
            session_ttl_hours: DEFAULT_SESSION_TTL_HOURS,
            db_slots: Arc::new(Semaphore::new(16)),
        }
    }
}

pub fn create_router(state: AppState, static_dir: Option<String>) -> Router {
    let router = Router::new()
        .route("/api/health", get(health))
        .route("/api/auth/register", post(register))
        .route("/api/auth/login", post(login))
        .route("/api/auth/logout", post(logout))
        .route("/api/me", get(me))
        .route("/api/services", get(list_services).post(create_service))
        .route("/api/services/{id}", patch(update_service))
        .route("/api/staff", get(list_staff))
        .route("/api/staff/me", get(staff_me))
        .route("/api/staff/me/services", put(update_my_services))
        .route("/api/availability", get(availability))
        .route("/api/bookings", get(list_bookings).post(create_booking))
        .route("/api/bookings/{id}", get(get_booking))
        .route("/api/bookings/{id}/status", patch(update_booking_status))
        .with_state(state);
    match static_dir {
        Some(dir) => router.fallback_service(ServeDir::new(dir)),
        None => router,
    }
}

type ApiResult = Result<Response, AppError>;

fn ok_json(value: Value) -> ApiResult {
    Ok((StatusCode::OK, Json(value)).into_response())
}

fn created_json(value: Value) -> ApiResult {
    Ok((StatusCode::CREATED, Json(value)).into_response())
}

fn no_content() -> ApiResult {
    Ok(StatusCode::NO_CONTENT.into_response())
}

fn json_body(payload: Result<Json<Value>, JsonRejection>) -> Result<Value, AppError> {
    payload
        .map(|Json(value)| value)
        .map_err(|_| AppError::validation("Request body must be valid JSON"))
}

async fn with_store<T, F>(state: &AppState, action: F) -> Result<T, AppError>
where
    T: Send + 'static,
    F: FnOnce(&dyn BookingStore) -> Result<T, AppError> + Send + 'static,
{
    let permit = state
        .db_slots
        .clone()
        .acquire_owned()
        .await
        .map_err(|_| AppError::internal("database is unavailable"))?;
    let store = state.store.clone();
    match tokio::task::spawn_blocking(move || {
        let _permit = permit;
        action(store.as_ref())
    })
    .await
    {
        Ok(result) => result,
        Err(error) => Err(AppError::internal(format!("database task failed: {error}"))),
    }
}

struct Auth {
    user: User,
    token_hash: String,
}

async fn require_auth(state: &AppState, headers: &HeaderMap) -> Result<Auth, AppError> {
    let header = headers
        .get("authorization")
        .and_then(|value| value.to_str().ok())
        .unwrap_or("");
    let token = header
        .strip_prefix("Bearer ")
        .map(str::trim)
        .filter(|value| !value.is_empty())
        .ok_or_else(|| AppError::unauthenticated("Authentication required"))?;
    let token_hash = sha256_hex(token);
    let lookup_hash = token_hash.clone();
    let session = with_store(state, move |store| store.find_session(&lookup_hash))
        .await?
        .ok_or_else(|| AppError::unauthenticated("Session is invalid or expired"))?;
    let now = state.clock.now();
    if session.expires_at <= now_iso(now) {
        let expired_hash = token_hash.clone();
        let _ = with_store(state, move |store| store.delete_session(&expired_hash)).await;
        return Err(AppError::unauthenticated("Session is invalid or expired"));
    }
    let user_id = session.user_id.clone();
    let user = with_store(state, move |store| store.find_user_by_id(&user_id))
        .await?
        .ok_or_else(|| AppError::unauthenticated("Session is invalid or expired"))?;
    Ok(Auth { user, token_hash })
}

async fn require_staff(state: &AppState, headers: &HeaderMap) -> Result<Auth, AppError> {
    let auth = require_auth(state, headers).await?;
    if auth.user.role != Role::Staff {
        return Err(AppError::forbidden("Staff access required"));
    }
    Ok(auth)
}

async fn create_session_for_user(
    state: &AppState,
    user_id: &str,
    now: DateTime<Utc>,
) -> Result<String, AppError> {
    let token = generate_token();
    let token_hash = sha256_hex(&token);
    let expires_at = now_iso(now + Duration::hours(state.session_ttl_hours));
    let session = Session {
        token_hash,
        user_id: user_id.to_string(),
        expires_at,
    };
    let now_text = now_iso(now);
    with_store(state, move |store| {
        store.create_session(session)?;
        store.delete_expired_sessions(&now_text)
    })
    .await?;
    Ok(token)
}

async fn staff_with_services(
    state: &AppState,
    staff: &crate::models::Staff,
) -> Result<StaffWithServices, AppError> {
    let staff_id = staff.id.clone();
    let service_ids =
        with_store(state, move |store| store.get_staff_service_ids(&staff_id)).await?;
    Ok(StaffWithServices {
        id: staff.id.clone(),
        name: staff.name.clone(),
        service_ids,
    })
}

async fn health() -> Json<Value> {
    Json(json!({ "status": "ok" }))
}

async fn register(
    State(state): State<AppState>,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    let body = json_body(payload)?;
    let input = parse_register_input(&body)?;
    let email = input.email.clone();
    if with_store(&state, move |store| store.find_user_by_email(&email))
        .await?
        .is_some()
    {
        return Err(AppError::conflict("Email is already registered"));
    }
    let now = state.clock.now();
    let password_hash = hash_password(&input.password)?;
    let user = with_store(&state, move |store| {
        store.create_user(NewUser {
            id: uuid::Uuid::new_v4().to_string(),
            name: input.name,
            email: input.email,
            password_hash,
            role: Role::Customer,
            created_at: now_iso(now),
        })
    })
    .await?;
    let token = create_session_for_user(&state, &user.id, now).await?;
    created_json(json!({ "user": user, "token": token }))
}

async fn login(
    State(state): State<AppState>,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    let body = json_body(payload)?;
    let input = parse_login_input(&body)?;
    let email = input.email.clone();
    let user = with_store(&state, move |store| store.find_user_by_email(&email))
        .await?
        .ok_or_else(|| AppError::unauthenticated("Email or password is incorrect"))?;
    if !verify_password(&input.password, &user.password_hash) {
        return Err(AppError::unauthenticated("Email or password is incorrect"));
    }
    let now = state.clock.now();
    let token = create_session_for_user(&state, &user.id, now).await?;
    ok_json(json!({ "user": user, "token": token }))
}

async fn logout(State(state): State<AppState>, headers: HeaderMap) -> ApiResult {
    let auth = require_auth(&state, &headers).await?;
    with_store(&state, move |store| store.delete_session(&auth.token_hash)).await?;
    no_content()
}

async fn me(State(state): State<AppState>, headers: HeaderMap) -> ApiResult {
    let auth = require_auth(&state, &headers).await?;
    ok_json(json!({ "user": auth.user }))
}

async fn list_services(
    State(state): State<AppState>,
    headers: HeaderMap,
    Query(query): Query<HashMap<String, String>>,
) -> ApiResult {
    let include_inactive = query.get("all").map(String::as_str) == Some("1");
    if include_inactive {
        let auth = require_auth(&state, &headers).await?;
        if auth.user.role != Role::Staff {
            return Err(AppError::forbidden(
                "Staff access required to list inactive services",
            ));
        }
    }
    let services = with_store(&state, move |store| store.list_services(include_inactive)).await?;
    ok_json(json!({ "services": services }))
}

async fn create_service(
    State(state): State<AppState>,
    headers: HeaderMap,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    require_staff(&state, &headers).await?;
    let body = json_body(payload)?;
    let ServiceInput {
        name,
        duration_minutes,
        price_cents,
    } = parse_service_input(&body)?;
    let now = state.clock.now();
    let service = with_store(&state, move |store| {
        store.create_service(NewService {
            id: uuid::Uuid::new_v4().to_string(),
            name,
            duration_minutes,
            price_cents,
            active: true,
            created_at: now_iso(now),
        })
    })
    .await?;
    created_json(json!({ "service": service }))
}

async fn update_service(
    State(state): State<AppState>,
    headers: HeaderMap,
    Path(id): Path<String>,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    require_staff(&state, &headers).await?;
    let body = json_body(payload)?;
    let patch: ServicePatch = parse_service_patch(&body)?;
    let updated = with_store(&state, move |store| store.update_service(&id, patch)).await?;
    let service = updated.ok_or_else(|| AppError::not_found("Service not found"))?;
    ok_json(json!({ "service": service }))
}

async fn list_staff(State(state): State<AppState>) -> ApiResult {
    let staff = with_store(&state, |store| store.list_staff()).await?;
    let mut result = Vec::with_capacity(staff.len());
    for member in &staff {
        result.push(staff_with_services(&state, member).await?);
    }
    ok_json(json!({ "staff": result }))
}

async fn staff_me(State(state): State<AppState>, headers: HeaderMap) -> ApiResult {
    let auth = require_staff(&state, &headers).await?;
    let user_id = auth.user.id.clone();
    let staff = with_store(&state, move |store| store.find_staff_by_user_id(&user_id))
        .await?
        .ok_or_else(|| AppError::not_found("Staff profile not found"))?;
    let result = staff_with_services(&state, &staff).await?;
    ok_json(json!({ "staff": result }))
}

async fn update_my_services(
    State(state): State<AppState>,
    headers: HeaderMap,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    let auth = require_staff(&state, &headers).await?;
    let body = json_body(payload)?;
    let service_ids = parse_service_ids(&body)?;
    let user_id = auth.user.id.clone();
    let staff = with_store(&state, move |store| store.find_staff_by_user_id(&user_id))
        .await?
        .ok_or_else(|| AppError::forbidden("Staff profile not found"))?;
    for service_id in &service_ids {
        let lookup = service_id.clone();
        let service = with_store(&state, move |store| store.find_service(&lookup)).await?;
        if service.is_none() {
            return Err(AppError::validation(format!(
                "Unknown service: {service_id}"
            )));
        }
    }
    let staff_id = staff.id.clone();
    let ids_for_save = service_ids.clone();
    with_store(&state, move |store| {
        store.set_staff_services(&staff_id, &ids_for_save)
    })
    .await?;
    let result = staff_with_services(&state, &staff).await?;
    ok_json(json!({ "staff": result }))
}

async fn availability(
    State(state): State<AppState>,
    Query(query): Query<HashMap<String, String>>,
) -> ApiResult {
    let service_id = query.get("serviceId").cloned().unwrap_or_default();
    let staff_id = query.get("staffId").cloned().unwrap_or_default();
    let date_raw = query.get("date").cloned().unwrap_or_default();
    if service_id.is_empty() || staff_id.is_empty() || date_raw.is_empty() {
        return Err(AppError::validation(
            "serviceId, staffId, and date are required",
        ));
    }
    let date = parse_date_only(&date_raw)
        .ok_or_else(|| AppError::validation("date must be YYYY-MM-DD"))?;
    let service_lookup = service_id.clone();
    let service = with_store(&state, move |store| store.find_service(&service_lookup))
        .await?
        .filter(|service| service.active)
        .ok_or_else(|| AppError::not_found("Service not found"))?;
    let staff_lookup = staff_id.clone();
    let staff = with_store(&state, move |store| store.find_staff_by_id(&staff_lookup))
        .await?
        .filter(|staff| staff.active)
        .ok_or_else(|| AppError::not_found("Staff member not found"))?;
    let staff_services =
        with_store(&state, move |store| store.get_staff_service_ids(&staff.id)).await?;
    if !staff_services.iter().any(|id| id == &service_id) {
        return Err(AppError::not_found(
            "Staff member does not provide this service",
        ));
    }
    let (from, to) =
        day_bounds_utc(&date).ok_or_else(|| AppError::validation("date must be YYYY-MM-DD"))?;
    let from_iso = now_iso(from);
    let to_iso = now_iso(to);
    let staff_id_for_busy = staff_id.clone();
    let busy = with_store(&state, move |store| {
        store.list_busy_bookings(&staff_id_for_busy, &from_iso, &to_iso)
    })
    .await?;
    let busy_ranges: Vec<(DateTime<Utc>, DateTime<Utc>)> = busy
        .into_iter()
        .filter_map(|booking| {
            Some((
                parse_utc_seconds(&booking.starts_at)?,
                parse_utc_seconds(&booking.ends_at)?,
            ))
        })
        .collect();
    let slots = generate_slots(&date, service.duration_minutes, &busy_ranges);
    ok_json(json!({
        "date": date,
        "serviceId": service_id,
        "staffId": staff_id,
        "slots": slots
    }))
}

async fn create_booking(
    State(state): State<AppState>,
    headers: HeaderMap,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    let auth = require_auth(&state, &headers).await?;
    if auth.user.role != Role::Customer {
        return Err(AppError::forbidden("Only customers can create bookings"));
    }
    let body = json_body(payload)?;
    let BookingInput {
        service_id,
        staff_id,
        starts_at,
        notes,
    } = parse_booking_input(&body)?;
    let service_lookup = service_id.clone();
    let service = with_store(&state, move |store| store.find_service(&service_lookup))
        .await?
        .filter(|service| service.active)
        .ok_or_else(|| AppError::not_found("Service not found"))?;
    let staff_lookup = staff_id.clone();
    let staff = with_store(&state, move |store| store.find_staff_by_id(&staff_lookup))
        .await?
        .filter(|staff| staff.active)
        .ok_or_else(|| AppError::not_found("Staff member not found"))?;
    let staff_id_for_services = staff.id.clone();
    let staff_services = with_store(&state, move |store| {
        store.get_staff_service_ids(&staff_id_for_services)
    })
    .await?;
    if !staff_services.iter().any(|id| id == &service.id) {
        return Err(AppError::not_found(
            "Staff member does not provide this service",
        ));
    }
    let now = state.clock.now();
    let start = parse_utc_seconds(&starts_at)
        .ok_or_else(|| AppError::validation("startsAt must be a future UTC timestamp"))?;
    if start <= now {
        return Err(AppError::validation(
            "startsAt must be a future UTC timestamp",
        ));
    }
    let minutes = i64::from(start.hour()) * 60 + i64::from(start.minute());
    let fits_slot = start.second() == 0
        && start.nanosecond() == 0
        && minutes >= SLOT_START_MINUTES
        && minutes + service.duration_minutes <= SLOT_END_MINUTES
        && (minutes - SLOT_START_MINUTES) % SLOT_STEP_MINUTES == 0;
    if !fits_slot {
        return Err(AppError::validation(
            "startsAt must be a 30-minute slot between 09:00 and 17:00 UTC that fits the service",
        ));
    }
    let ends_at = booking_ends_at(start, service.duration_minutes);
    let now_text = now_iso(now);
    let booking = with_store(&state, move |store| {
        store.create_booking_if_available(NewBooking {
            id: uuid::Uuid::new_v4().to_string(),
            customer_id: auth.user.id,
            staff_id: staff.id,
            service_id: service.id,
            starts_at,
            ends_at,
            status: BookingStatus::Pending,
            notes,
            created_at: now_text.clone(),
            updated_at: now_text,
        })
    })
    .await?
    .ok_or_else(|| AppError::conflict("Time slot is not available"))?;
    created_json(json!({ "booking": booking }))
}

async fn list_bookings(State(state): State<AppState>, headers: HeaderMap) -> ApiResult {
    let auth = require_auth(&state, &headers).await?;
    let bookings = if auth.user.role == Role::Staff {
        with_store(&state, |store| store.list_bookings(None)).await?
    } else {
        let customer_id = auth.user.id.clone();
        with_store(&state, move |store| store.list_bookings(Some(&customer_id))).await?
    };
    let page: Vec<Booking> = bookings.into_iter().take(QUERY_PAGE_SIZE).collect();
    ok_json(json!({ "bookings": page }))
}

async fn get_booking(
    State(state): State<AppState>,
    headers: HeaderMap,
    Path(id): Path<String>,
) -> ApiResult {
    let auth = require_auth(&state, &headers).await?;
    let booking = with_store(&state, move |store| store.find_booking(&id))
        .await?
        .ok_or_else(|| AppError::not_found("Booking not found"))?;
    if auth.user.role != Role::Staff && booking.customer_id != auth.user.id {
        return Err(AppError::forbidden("You can only view your own bookings"));
    }
    ok_json(json!({ "booking": booking }))
}

async fn update_booking_status(
    State(state): State<AppState>,
    headers: HeaderMap,
    Path(id): Path<String>,
    payload: Result<Json<Value>, JsonRejection>,
) -> ApiResult {
    let auth = require_auth(&state, &headers).await?;
    let booking = with_store(&state, move |store| store.find_booking(&id))
        .await?
        .ok_or_else(|| AppError::not_found("Booking not found"))?;
    let body = json_body(payload)?;
    let status_text = body
        .get("status")
        .and_then(Value::as_str)
        .ok_or_else(|| AppError::validation("status is required"))?;
    let status = BookingStatus::parse(status_text)
        .filter(|value| *value != BookingStatus::Pending)
        .ok_or_else(|| AppError::validation("status must be confirmed, declined, or cancelled"))?;

    if auth.user.role == Role::Staff {
        if status != BookingStatus::Confirmed && status != BookingStatus::Declined {
            return Err(AppError::validation(
                "Staff can only confirm or decline bookings",
            ));
        }
        if booking.status != BookingStatus::Pending {
            return Err(AppError::conflict(
                "Only pending bookings can be confirmed or declined",
            ));
        }
    } else {
        if booking.customer_id != auth.user.id {
            return Err(AppError::forbidden("You can only change your own bookings"));
        }
        if status != BookingStatus::Cancelled {
            return Err(AppError::forbidden("Customers can only cancel bookings"));
        }
        if !booking.status.is_active() {
            return Err(AppError::conflict("This booking cannot be cancelled"));
        }
    }
    let now = state.clock.now();
    if auth.user.role != Role::Staff {
        let starts_at = parse_utc_seconds(&booking.starts_at)
            .ok_or_else(|| AppError::internal("stored booking has an invalid start time"))?;
        if !can_customer_cancel(booking.status, starts_at, now) {
            return Err(AppError::validation(
                "Bookings can only be cancelled more than 24 hours before start",
            ));
        }
    }

    let booking_id = booking.id.clone();
    let updated_at = now_iso(now);
    let updated = with_store(&state, move |store| {
        store.update_booking_status(&booking_id, status, &updated_at)
    })
    .await?
    .ok_or_else(|| AppError::not_found("Booking not found"))?;
    ok_json(json!({ "booking": updated }))
}
