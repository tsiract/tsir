use booking_api::domain::{
    can_customer_cancel, day_bounds_utc, generate_slots, is_bookable_start, parse_date_only,
    parse_utc_seconds,
};
use booking_api::models::BookingStatus;
use chrono::{DateTime, Duration, Utc};

fn at(value: &str) -> DateTime<Utc> {
    parse_utc_seconds(value).expect("timestamp")
}

#[test]
fn timestamps_must_be_canonical_utc_seconds() {
    assert!(parse_utc_seconds("2026-12-01T10:00:00Z").is_some());
    assert!(parse_utc_seconds("2026-12-01T10:00:00.000Z").is_none());
    assert!(parse_utc_seconds("2026-12-01T12:00:00+02:00").is_none());
    assert!(parse_utc_seconds("2026-02-30T10:00:00Z").is_none());
    assert!(parse_utc_seconds("not-a-timestamp").is_none());
}

#[test]
fn slot_windows_follow_the_contract() {
    let duration = 60;
    assert!(is_bookable_start(at("2026-12-01T09:00:00Z"), duration));
    assert!(is_bookable_start(at("2026-12-01T16:00:00Z"), duration));
    assert!(!is_bookable_start(at("2026-12-01T16:30:00Z"), duration));
    assert!(!is_bookable_start(at("2026-12-01T08:30:00Z"), duration));
    assert!(!is_bookable_start(at("2026-12-01T10:15:00Z"), duration));
    assert!(is_bookable_start(at("2026-12-01T15:00:00Z"), 120));
    assert!(!is_bookable_start(at("2026-12-01T15:30:00Z"), 120));
}

#[test]
fn slots_skip_busy_ranges() {
    let busy = vec![(at("2026-12-01T10:00:00Z"), at("2026-12-01T11:00:00Z"))];
    let slots = generate_slots("2026-12-01", 60, &busy);
    assert_eq!(slots.len(), 12);
    assert!(slots.contains(&"2026-12-01T09:00:00Z".to_string()));
    assert!(!slots.contains(&"2026-12-01T09:30:00Z".to_string()));
    assert!(!slots.contains(&"2026-12-01T10:00:00Z".to_string()));
    assert!(!slots.contains(&"2026-12-01T10:30:00Z".to_string()));
    assert!(slots.contains(&"2026-12-01T11:00:00Z".to_string()));
}

#[test]
fn cancellation_needs_more_than_24_hours_and_active_status() {
    let now = at("2026-12-01T08:00:00Z");
    let exactly_24h = at("2026-12-02T08:00:00Z");
    let later = at("2026-12-02T08:00:01Z");
    assert!(!can_customer_cancel(
        BookingStatus::Pending,
        exactly_24h,
        now
    ));
    assert!(can_customer_cancel(BookingStatus::Pending, later, now));
    assert!(can_customer_cancel(BookingStatus::Confirmed, later, now));
    assert!(!can_customer_cancel(BookingStatus::Cancelled, later, now));
    assert!(!can_customer_cancel(BookingStatus::Declined, later, now));
    let _ = Duration::hours(1);
}

#[test]
fn date_and_day_bounds() {
    assert_eq!(
        parse_date_only("2026-12-01"),
        Some("2026-12-01".to_string())
    );
    assert_eq!(parse_date_only("2026-2-1"), None);
    assert_eq!(parse_date_only("2026-02-30"), None);
    let (from, to) = day_bounds_utc("2026-12-01").expect("bounds");
    assert_eq!(from, at("2026-12-01T00:00:00Z"));
    assert_eq!(to, at("2026-12-02T00:00:00Z"));
}
