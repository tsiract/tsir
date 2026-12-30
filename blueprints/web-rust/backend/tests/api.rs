use axum::body::Body;
use axum::http::{Request, StatusCode};
use axum::Router;
use booking_api::app::{create_router, AppState};
use booking_api::clock::{Clock, TestClock};
use booking_api::db::sqlite::SqliteStore;
use booking_api::db::BookingStore;
use booking_api::password::{hash_password, sha256_hex};
use chrono::{DateTime, Duration, Utc};
use serde_json::{json, Value};
use std::sync::Arc;
use tower::ServiceExt;

const SERVICE_60: &str = "11111111-1111-4111-8111-111111111111";
const SERVICE_30: &str = "22222222-2222-4222-8222-222222222222";
const SERVICE_120: &str = "33333333-3333-4333-8333-333333333333";
const STAFF_ID: &str = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb";
const STAFF_EMAIL: &str = "staff@example.test";
const STAFF_PASSWORD: &str = "password123";

struct TestContext {
    app: Router,
    store: Arc<SqliteStore>,
    clock: Arc<TestClock>,
}

fn base_now() -> DateTime<Utc> {
    DateTime::parse_from_rfc3339("2026-06-01T08:00:00Z")
        .expect("fixed timestamp")
        .with_timezone(&Utc)
}

fn setup() -> TestContext {
    let store = Arc::new(SqliteStore::open_in_memory().expect("in-memory store"));
    let clock = Arc::new(TestClock::new(base_now()));
    let mut state = AppState::new(store.clone(), clock.clone());
    state.session_ttl_hours = 24 * 40;
    let app = create_router(state, None);
    TestContext { app, store, clock }
}

fn seed(ctx: &TestContext) {
    let hash = hash_password(STAFF_PASSWORD).expect("hash seed password");
    ctx.store.seed_development(&hash).expect("seed store");
}

async fn send(
    app: &Router,
    method: &str,
    uri: &str,
    token: Option<&str>,
    body: Option<Value>,
) -> (StatusCode, Value) {
    let mut builder = Request::builder().method(method).uri(uri);
    if let Some(token) = token {
        builder = builder.header("authorization", format!("Bearer {token}"));
    }
    let request = match body {
        Some(body) => builder
            .header("content-type", "application/json")
            .body(Body::from(body.to_string()))
            .expect("request"),
        None => builder.body(Body::empty()).expect("request"),
    };
    let response = app.clone().oneshot(request).await.expect("response");
    let status = response.status();
    let bytes = axum::body::to_bytes(response.into_body(), usize::MAX)
        .await
        .expect("body");
    let value = if bytes.is_empty() {
        Value::Null
    } else {
        serde_json::from_slice(&bytes).unwrap_or(Value::Null)
    };
    (status, value)
}

async fn send_raw(app: &Router, method: &str, uri: &str, raw: &str) -> (StatusCode, Value) {
    let request = Request::builder()
        .method(method)
        .uri(uri)
        .header("content-type", "application/json")
        .body(Body::from(raw.to_string()))
        .expect("request");
    let response = app.clone().oneshot(request).await.expect("response");
    let status = response.status();
    let bytes = axum::body::to_bytes(response.into_body(), usize::MAX)
        .await
        .expect("body");
    let value = serde_json::from_slice(&bytes).unwrap_or(Value::Null);
    (status, value)
}

async fn register_customer(app: &Router, name: &str, email: &str) -> String {
    let (status, body) = send(
        app,
        "POST",
        "/api/auth/register",
        None,
        Some(json!({ "name": name, "email": email, "password": "password123" })),
    )
    .await;
    assert_eq!(status, StatusCode::CREATED, "register failed: {body}");
    body["token"].as_str().expect("token").to_string()
}

async fn login(app: &Router, email: &str, password: &str) -> String {
    let (status, body) = send(
        app,
        "POST",
        "/api/auth/login",
        None,
        Some(json!({ "email": email, "password": password })),
    )
    .await;
    assert_eq!(status, StatusCode::OK, "login failed: {body}");
    body["token"].as_str().expect("token").to_string()
}

async fn create_booking(
    app: &Router,
    token: &str,
    service_id: &str,
    starts_at: &str,
    notes: &str,
) -> (StatusCode, Value) {
    send(
        app,
        "POST",
        "/api/bookings",
        Some(token),
        Some(json!({
            "serviceId": service_id,
            "staffId": STAFF_ID,
            "startsAt": starts_at,
            "notes": notes
        })),
    )
    .await
}

#[tokio::test]
async fn health_and_auth_flow() {
    let ctx = setup();

    let (status, body) = send(&ctx.app, "GET", "/api/health", None, None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body, json!({ "status": "ok" }));

    let (status, body) = send(
        &ctx.app,
        "POST",
        "/api/auth/register",
        None,
        Some(json!({
            "name": "  Alice Example  ",
            "email": "Alice@Example.TEST",
            "password": "password123"
        })),
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);
    assert_eq!(body["user"]["name"], "Alice Example");
    assert_eq!(body["user"]["email"], "alice@example.test");
    assert_eq!(body["user"]["role"], "customer");
    assert!(body["user"].get("passwordHash").is_none());
    assert!(body["user"].get("password_hash").is_none());
    let token = body["token"].as_str().expect("token").to_string();

    let (status, duplicate) = send(
        &ctx.app,
        "POST",
        "/api/auth/register",
        None,
        Some(json!({
            "name": "Alice Again",
            "email": "alice@example.test",
            "password": "password123"
        })),
    )
    .await;
    assert_eq!(status, StatusCode::CONFLICT);
    assert_eq!(duplicate["code"], "CONFLICT");

    let (status, me) = send(&ctx.app, "GET", "/api/me", Some(&token), None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(me["user"]["email"], "alice@example.test");

    let (status, _) = send(&ctx.app, "GET", "/api/me", None, None).await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);
    let (status, _) = send(&ctx.app, "GET", "/api/me", Some("not-a-token"), None).await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/auth/login",
        None,
        Some(json!({ "email": "alice@example.test", "password": "wrong-password" })),
    )
    .await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/auth/login",
        None,
        Some(json!({ "email": "missing@example.test", "password": "password123" })),
    )
    .await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);

    let second_token = login(&ctx.app, "ALICE@example.test", "password123").await;
    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/auth/logout",
        Some(&second_token),
        None,
    )
    .await;
    assert_eq!(status, StatusCode::NO_CONTENT);
    let (status, _) = send(&ctx.app, "GET", "/api/me", Some(&second_token), None).await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);

    let (status, _) = send(&ctx.app, "POST", "/api/auth/logout", Some(&token), None).await;
    assert_eq!(status, StatusCode::NO_CONTENT);
}

#[tokio::test]
async fn expired_sessions_are_rejected_and_removed() {
    let ctx = setup();
    let token = register_customer(&ctx.app, "Alice", "alice@example.test").await;
    let hash = sha256_hex(&token);
    assert!(ctx.store.find_session(&hash).unwrap().is_some());

    ctx.clock
        .set(base_now() + Duration::hours(24 * 40) + Duration::seconds(1));
    let (status, body) = send(&ctx.app, "GET", "/api/me", Some(&token), None).await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);
    assert_eq!(body["code"], "UNAUTHENTICATED");
    assert!(ctx.store.find_session(&hash).unwrap().is_none());
}

#[tokio::test]
async fn services_staff_and_permissions() {
    let ctx = setup();
    seed(&ctx);

    let (status, body) = send(&ctx.app, "GET", "/api/services", None, None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["services"].as_array().expect("array").len(), 3);
    assert_eq!(body["services"][0]["name"], "Follow-up Session");
    assert!(body["services"]
        .as_array()
        .expect("array")
        .iter()
        .any(|service| service["id"] == SERVICE_30));

    let (status, _) = send(&ctx.app, "GET", "/api/services?all=1", None, None).await;
    assert_eq!(status, StatusCode::UNAUTHORIZED);

    let customer_token = register_customer(&ctx.app, "Alice", "alice@example.test").await;
    let (status, _) = send(
        &ctx.app,
        "GET",
        "/api/services?all=1",
        Some(&customer_token),
        None,
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);

    let staff_token = login(&ctx.app, STAFF_EMAIL, STAFF_PASSWORD).await;
    let (status, body) = send(
        &ctx.app,
        "GET",
        "/api/services?all=1",
        Some(&staff_token),
        None,
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["services"].as_array().expect("array").len(), 3);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/services",
        Some(&customer_token),
        Some(json!({ "name": "Hack", "durationMinutes": 30 })),
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);

    let (status, body) = send(
        &ctx.app,
        "POST",
        "/api/services",
        Some(&staff_token),
        Some(json!({ "name": "Quick Review", "durationMinutes": 45, "priceCents": 5000 })),
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);
    assert_eq!(body["service"]["active"], true);
    let new_service_id = body["service"]["id"].as_str().expect("id").to_string();

    let (status, body) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/services/{new_service_id}"),
        Some(&staff_token),
        Some(json!({ "active": false, "priceCents": 4500 })),
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["service"]["active"], false);
    assert_eq!(body["service"]["priceCents"], 4500);

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        "/api/services/00000000-0000-4000-8000-000000000000",
        Some(&staff_token),
        Some(json!({ "name": "Missing" })),
    )
    .await;
    assert_eq!(status, StatusCode::NOT_FOUND);

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/services/{new_service_id}"),
        Some(&staff_token),
        Some(json!({})),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/services",
        Some(&staff_token),
        Some(json!({ "name": "Too Long", "durationMinutes": 10 })),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, body) = send(&ctx.app, "GET", "/api/staff", None, None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["staff"].as_array().expect("array").len(), 1);
    assert_eq!(body["staff"][0]["name"], "Alex Morgan");
    assert_eq!(
        body["staff"][0]["serviceIds"]
            .as_array()
            .expect("ids")
            .len(),
        3
    );

    let (status, body) = send(&ctx.app, "GET", "/api/staff/me", Some(&staff_token), None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["staff"]["id"], STAFF_ID);
    let (status, _) = send(
        &ctx.app,
        "GET",
        "/api/staff/me",
        Some(&customer_token),
        None,
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);

    let (status, body) = send(
        &ctx.app,
        "PUT",
        "/api/staff/me/services",
        Some(&staff_token),
        Some(json!({ "serviceIds": [SERVICE_60] })),
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["staff"]["serviceIds"], json!([SERVICE_60]));

    let (status, _) = send(
        &ctx.app,
        "PUT",
        "/api/staff/me/services",
        Some(&staff_token),
        Some(json!({ "serviceIds": ["unknown-service"] })),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, body) = send(&ctx.app, "GET", "/api/staff", None, None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["staff"][0]["serviceIds"], json!([SERVICE_60]));
}

#[tokio::test]
async fn availability_slots_exclude_busy_ranges() {
    let ctx = setup();
    seed(&ctx);

    let (status, _) = send(&ctx.app, "GET", "/api/availability", None, None).await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "GET",
        &format!("/api/availability?serviceId={SERVICE_60}&staffId={STAFF_ID}&date=06-02-2026"),
        None,
        None,
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "GET",
        &format!("/api/availability?serviceId={SERVICE_60}&staffId=missing&date=2026-06-02"),
        None,
        None,
    )
    .await;
    assert_eq!(status, StatusCode::NOT_FOUND);

    let (status, body) = send(
        &ctx.app,
        "GET",
        &format!("/api/availability?serviceId={SERVICE_60}&staffId={STAFF_ID}&date=2026-06-02"),
        None,
        None,
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    let slots = body["slots"].as_array().expect("slots");
    assert_eq!(slots.len(), 15);
    assert_eq!(slots[0], "2026-06-02T09:00:00Z");
    assert_eq!(slots[slots.len() - 1], "2026-06-02T16:00:00Z");

    let (status, body) = send(
        &ctx.app,
        "GET",
        &format!("/api/availability?serviceId={SERVICE_120}&staffId={STAFF_ID}&date=2026-06-02"),
        None,
        None,
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    let slots_120 = body["slots"].as_array().expect("slots");
    assert_eq!(slots_120[0], "2026-06-02T09:00:00Z");
    assert_eq!(slots_120[slots_120.len() - 1], "2026-06-02T15:00:00Z");

    // New service not assigned to the seeded staff member.
    let staff_token = login(&ctx.app, STAFF_EMAIL, STAFF_PASSWORD).await;
    let (_, created) = send(
        &ctx.app,
        "POST",
        "/api/services",
        Some(&staff_token),
        Some(json!({ "name": "Unassigned", "durationMinutes": 30 })),
    )
    .await;
    let unassigned_id = created["service"]["id"].as_str().expect("id").to_string();
    let (status, _) = send(
        &ctx.app,
        "GET",
        &format!("/api/availability?serviceId={unassigned_id}&staffId={STAFF_ID}&date=2026-06-02"),
        None,
        None,
    )
    .await;
    assert_eq!(status, StatusCode::NOT_FOUND);

    let customer_token = register_customer(&ctx.app, "Alice", "alice@example.test").await;
    let (status, _) = create_booking(
        &ctx.app,
        &customer_token,
        SERVICE_60,
        "2026-06-02T10:00:00Z",
        "",
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);

    let (status, body) = send(
        &ctx.app,
        "GET",
        &format!("/api/availability?serviceId={SERVICE_60}&staffId={STAFF_ID}&date=2026-06-02"),
        None,
        None,
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    let slots = body["slots"].as_array().expect("slots");
    assert!(!slots.contains(&json!("2026-06-02T09:30:00Z")));
    assert!(!slots.contains(&json!("2026-06-02T10:00:00Z")));
    assert!(slots.contains(&json!("2026-06-02T09:00:00Z")));
    assert!(slots.contains(&json!("2026-06-02T11:00:00Z")));
}

#[tokio::test]
async fn booking_rules_conflicts_and_status_transitions() {
    let ctx = setup();
    seed(&ctx);
    let staff_token = login(&ctx.app, STAFF_EMAIL, STAFF_PASSWORD).await;
    let alice_token = register_customer(&ctx.app, "Alice", "alice@example.test").await;
    let bob_token = register_customer(&ctx.app, "Bob", "bob@example.test").await;

    let (status, _) = create_booking(
        &ctx.app,
        &staff_token,
        SERVICE_60,
        "2026-06-02T10:00:00Z",
        "",
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);

    let (status, body) = create_booking(
        &ctx.app,
        &alice_token,
        SERVICE_60,
        "2026-06-02T10:00:00Z",
        "  First visit  ",
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);
    let first_id = body["booking"]["id"].as_str().expect("id").to_string();
    assert_eq!(body["booking"]["status"], "pending");
    assert_eq!(body["booking"]["notes"], "First visit");
    assert_eq!(body["booking"]["endsAt"], "2026-06-02T11:00:00Z");

    let (status, conflict) =
        create_booking(&ctx.app, &bob_token, SERVICE_60, "2026-06-02T10:00:00Z", "").await;
    assert_eq!(status, StatusCode::CONFLICT);
    assert_eq!(conflict["code"], "CONFLICT");

    let (status, _) =
        create_booking(&ctx.app, &bob_token, SERVICE_60, "2026-06-02T09:30:00Z", "").await;
    assert_eq!(status, StatusCode::CONFLICT);

    let (status, body) =
        create_booking(&ctx.app, &bob_token, SERVICE_60, "2026-06-02T11:00:00Z", "").await;
    assert_eq!(status, StatusCode::CREATED);
    let second_id = body["booking"]["id"].as_str().expect("id").to_string();

    for invalid_start in [
        "2026-06-02T10:15:00Z",
        "2026-06-02T08:00:00Z",
        "2026-06-02T16:30:00Z",
        "2026-05-01T10:00:00Z",
        "2026-06-02T10:00:00.000Z",
    ] {
        let (status, _) = create_booking(&ctx.app, &bob_token, SERVICE_60, invalid_start, "").await;
        assert_eq!(status, StatusCode::BAD_REQUEST, "start {invalid_start}");
    }

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/bookings",
        Some(&bob_token),
        Some(json!({
            "serviceId": "missing",
            "staffId": STAFF_ID,
            "startsAt": "2026-06-02T13:00:00Z"
        })),
    )
    .await;
    assert_eq!(status, StatusCode::NOT_FOUND);

    let (status, body) = send(&ctx.app, "GET", "/api/bookings", Some(&alice_token), None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["bookings"].as_array().expect("bookings").len(), 1);
    assert_eq!(body["bookings"][0]["id"], first_id);

    let (status, body) = send(&ctx.app, "GET", "/api/bookings", Some(&staff_token), None).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["bookings"].as_array().expect("bookings").len(), 2);

    let (status, _) = send(
        &ctx.app,
        "GET",
        &format!("/api/bookings/{first_id}"),
        Some(&bob_token),
        None,
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);
    let (status, _) = send(
        &ctx.app,
        "GET",
        &format!("/api/bookings/{first_id}"),
        Some(&staff_token),
        None,
    )
    .await;
    assert_eq!(status, StatusCode::OK);

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{first_id}/status"),
        Some(&alice_token),
        Some(json!({ "status": "confirmed" })),
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);

    let (status, body) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{first_id}/status"),
        Some(&staff_token),
        Some(json!({ "status": "confirmed" })),
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["booking"]["status"], "confirmed");

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{first_id}/status"),
        Some(&staff_token),
        Some(json!({ "status": "declined" })),
    )
    .await;
    assert_eq!(status, StatusCode::CONFLICT);

    let (status, body) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{second_id}/status"),
        Some(&staff_token),
        Some(json!({ "status": "declined" })),
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["booking"]["status"], "declined");

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{second_id}/status"),
        Some(&staff_token),
        Some(json!({ "status": "cancelled" })),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{first_id}/status"),
        Some(&bob_token),
        Some(json!({ "status": "cancelled" })),
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);

    let (status, body) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{first_id}/status"),
        Some(&alice_token),
        Some(json!({ "status": "cancelled" })),
    )
    .await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(body["booking"]["status"], "cancelled");

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{first_id}/status"),
        Some(&alice_token),
        Some(json!({ "status": "cancelled" })),
    )
    .await;
    assert_eq!(status, StatusCode::CONFLICT);

    // Cancellation window: 24 hours exactly is not enough.
    let (status, later) = create_booking(
        &ctx.app,
        &alice_token,
        SERVICE_60,
        "2026-06-03T10:00:00Z",
        "",
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);
    let later_id = later["booking"]["id"].as_str().expect("id").to_string();
    ctx.clock.set(
        DateTime::parse_from_rfc3339("2026-06-02T10:00:00Z")
            .expect("timestamp")
            .with_timezone(&Utc),
    );
    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{later_id}/status"),
        Some(&alice_token),
        Some(json!({ "status": "cancelled" })),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        &format!("/api/bookings/{later_id}/status"),
        Some(&alice_token),
        Some(json!({ "status": "confirmed" })),
    )
    .await;
    assert_eq!(status, StatusCode::FORBIDDEN);
}

#[tokio::test]
async fn validation_and_malformed_requests() {
    let ctx = setup();

    let cases: Vec<(&str, Value)> = vec![
        (
            "/api/auth/register",
            json!({ "name": "", "email": "a@b.co", "password": "password123" }),
        ),
        (
            "/api/auth/register",
            json!({ "name": "A", "email": "not-an-email", "password": "password123" }),
        ),
        (
            "/api/auth/register",
            json!({ "name": "A", "email": "a@b.co", "password": "short" }),
        ),
        ("/api/auth/register", json!(["not", "an", "object"])),
    ];
    for (uri, body) in cases {
        let (status, response) = send(&ctx.app, "POST", uri, None, Some(body.clone())).await;
        assert_eq!(status, StatusCode::BAD_REQUEST, "body {body}");
        assert_eq!(response["code"], "VALIDATION_ERROR");
    }

    let (status, _) = send_raw(&ctx.app, "POST", "/api/auth/register", "{not json").await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/auth/login",
        None,
        Some(json!({ "email": "a@b.co" })),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    seed(&ctx);
    let customer_token = register_customer(&ctx.app, "Alice", "alice@example.test").await;
    let long_notes = "x".repeat(501);
    let (status, body) = create_booking(
        &ctx.app,
        &customer_token,
        SERVICE_60,
        "2026-06-02T10:00:00Z",
        &long_notes,
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);
    assert_eq!(body["code"], "VALIDATION_ERROR");

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/bookings",
        Some(&customer_token),
        Some(json!({
            "serviceId": SERVICE_60,
            "staffId": STAFF_ID,
            "startsAt": "not-a-date"
        })),
    )
    .await;
    assert_eq!(status, StatusCode::BAD_REQUEST);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/bookings",
        Some(&customer_token),
        Some(json!({ "serviceId": SERVICE_60, "staffId": STAFF_ID, "startsAt": "2026-06-02T10:00:00Z" })),
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);

    let (status, _) = send(
        &ctx.app,
        "PATCH",
        "/api/bookings/missing/status",
        Some(&customer_token),
        Some(json!({ "status": "cancelled" })),
    )
    .await;
    assert_eq!(status, StatusCode::NOT_FOUND);

    let (status, _) = send(
        &ctx.app,
        "POST",
        "/api/auth/register",
        None,
        Some(json!({
            "name": "Eve",
            "email": "eve@example.test",
            "password": "password123"
        })),
    )
    .await;
    assert_eq!(status, StatusCode::CREATED);
}

#[tokio::test]
async fn accepts_parallel_booking_requests() {
    let ctx = setup();
    seed(&ctx);
    let token = register_customer(&ctx.app, "Alice", "alice@example.test").await;

    let mut handles = Vec::new();
    for _ in 0..8 {
        let app = ctx.app.clone();
        let token = token.clone();
        handles.push(tokio::spawn(async move {
            create_booking(&app, &token, SERVICE_60, "2026-06-02T10:00:00Z", "").await
        }));
    }
    let mut created = 0;
    let mut conflicts = 0;
    for handle in handles {
        let (status, _) = handle.await.expect("task");
        match status {
            StatusCode::CREATED => created += 1,
            StatusCode::CONFLICT => conflicts += 1,
            other => panic!("unexpected status: {other}"),
        }
    }
    // SQLite serializes writers; the overlap check runs inside one store lock, so
    // only one booking at the same slot can be created.
    assert_eq!(created, 1);
    assert_eq!(conflicts, 7);
}

#[tokio::test]
async fn migrations_persist_and_seed_is_idempotent() {
    let path =
        std::env::temp_dir().join(format!("tsir-booking-rust-{}.sqlite", uuid::Uuid::new_v4()));
    {
        let store = SqliteStore::open(&path).expect("open file store");
        let hash = hash_password(STAFF_PASSWORD).expect("hash");
        store.seed_development(&hash).expect("seed");
        store.seed_development(&hash).expect("seed again");
        assert_eq!(store.list_services(true).unwrap().len(), 3);
        assert_eq!(store.list_staff().unwrap().len(), 1);
    }
    {
        let store = Arc::new(SqliteStore::open(&path).expect("reopen"));
        let clock = Arc::new(TestClock::new(base_now()));
        let state = AppState::new(store, clock);
        let app = create_router(state, None);
        let token = login(&app, STAFF_EMAIL, STAFF_PASSWORD).await;
        let (status, body) = send(&app, "GET", "/api/staff/me", Some(&token), None).await;
        assert_eq!(status, StatusCode::OK);
        assert_eq!(body["staff"]["id"], STAFF_ID);
        let (status, body) = send(&app, "GET", "/api/services", None, None).await;
        assert_eq!(status, StatusCode::OK);
        assert_eq!(body["services"].as_array().expect("services").len(), 3);
    }
    let _ = std::fs::remove_file(&path);
    let _ = std::fs::remove_file(path.with_extension("sqlite-wal"));
    let _ = std::fs::remove_file(path.with_extension("sqlite-shm"));
}

#[test]
fn clock_trait_is_usable() {
    let clock = TestClock::new(base_now());
    assert_eq!(clock.now(), base_now());
    clock.set(base_now() + Duration::hours(1));
    assert_eq!(clock.now(), base_now() + Duration::hours(1));
}
