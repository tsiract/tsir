use booking_api::db::sqlite::{SqliteStore, SEED_STAFF_EMAIL, SEED_STAFF_PASSWORD};
use booking_api::password::hash_password;

fn main() -> anyhow::Result<()> {
    let database_path =
        std::env::var("DATABASE_PATH").unwrap_or_else(|_| "data/booking.sqlite".to_string());
    let store = SqliteStore::open(&database_path)?;
    let password_hash = hash_password(SEED_STAFF_PASSWORD)?;
    store.seed_development(&password_hash)?;
    println!("Seeded {database_path}");
    println!("Staff login: {SEED_STAFF_EMAIL} / {SEED_STAFF_PASSWORD}");
    Ok(())
}
