pub mod sqlite;

use crate::errors::AppError;
use crate::models::{
    Booking, BookingStatus, NewBooking, NewService, NewUser, Service, ServicePatch, Session, Staff,
    User,
};

/// Persistence boundary. Routes and domain rules depend only on this trait.
/// A PostgreSQL implementation can replace `SqliteStore` without changing routes.
pub trait BookingStore: Send + Sync {
    fn create_user(&self, input: NewUser) -> Result<User, AppError>;
    fn find_user_by_email(&self, email: &str) -> Result<Option<User>, AppError>;
    fn find_user_by_id(&self, id: &str) -> Result<Option<User>, AppError>;

    fn create_session(&self, session: Session) -> Result<(), AppError>;
    fn find_session(&self, token_hash: &str) -> Result<Option<Session>, AppError>;
    fn delete_session(&self, token_hash: &str) -> Result<(), AppError>;
    fn delete_expired_sessions(&self, now_iso: &str) -> Result<(), AppError>;

    fn list_services(&self, include_inactive: bool) -> Result<Vec<Service>, AppError>;
    fn find_service(&self, id: &str) -> Result<Option<Service>, AppError>;
    fn create_service(&self, input: NewService) -> Result<Service, AppError>;
    fn update_service(&self, id: &str, patch: ServicePatch) -> Result<Option<Service>, AppError>;

    fn list_staff(&self) -> Result<Vec<Staff>, AppError>;
    fn find_staff_by_id(&self, id: &str) -> Result<Option<Staff>, AppError>;
    fn find_staff_by_user_id(&self, user_id: &str) -> Result<Option<Staff>, AppError>;
    fn get_staff_service_ids(&self, staff_id: &str) -> Result<Vec<String>, AppError>;
    fn set_staff_services(&self, staff_id: &str, service_ids: &[String]) -> Result<(), AppError>;

    fn list_bookings(&self, customer_id: Option<&str>) -> Result<Vec<Booking>, AppError>;
    fn find_booking(&self, id: &str) -> Result<Option<Booking>, AppError>;
    fn list_busy_bookings(
        &self,
        staff_id: &str,
        from_iso: &str,
        to_iso: &str,
    ) -> Result<Vec<Booking>, AppError>;
    /// Atomically inserts the booking only when no overlapping pending/confirmed
    /// booking exists for the same staff member. Returns `None` when the slot is taken.
    fn create_booking_if_available(&self, input: NewBooking) -> Result<Option<Booking>, AppError>;
    fn update_booking_status(
        &self,
        id: &str,
        status: BookingStatus,
        updated_at: &str,
    ) -> Result<Option<Booking>, AppError>;
}
