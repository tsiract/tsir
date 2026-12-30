use booking_api::app::{create_router, AppState};
use booking_api::clock::SystemClock;
use booking_api::db::sqlite::SqliteStore;
use std::path::PathBuf;
use std::sync::Arc;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let database_path =
        std::env::var("DATABASE_PATH").unwrap_or_else(|_| "data/booking.sqlite".to_string());
    let host = std::env::var("HOST").unwrap_or_else(|_| "127.0.0.1".to_string());
    let port: u16 = std::env::var("PORT")
        .ok()
        .and_then(|value| value.parse().ok())
        .unwrap_or(8080);
    let static_dir = std::env::var("STATIC_DIR").unwrap_or_else(|_| "../frontend/dist".to_string());

    let store = Arc::new(SqliteStore::open(&database_path)?);
    let mut state = AppState::new(store, Arc::new(SystemClock));
    if let Some(ttl) = std::env::var("SESSION_TTL_HOURS")
        .ok()
        .and_then(|value| value.parse::<i64>().ok())
        .filter(|value| *value > 0)
    {
        state.session_ttl_hours = ttl;
    }
    let static_path = PathBuf::from(&static_dir);
    let static_arg = if static_path.is_dir() {
        Some(static_dir)
    } else {
        eprintln!(
            "static directory {} not found; API only (build the frontend with `bun run build`)",
            static_path.display()
        );
        None
    };

    let router = create_router(state, static_arg);
    let listener = tokio::net::TcpListener::bind((host.as_str(), port)).await?;
    eprintln!("booking-api listening on http://{host}:{port}");
    axum::serve(listener, router)
        .with_graceful_shutdown(shutdown_signal())
        .await?;
    Ok(())
}

async fn shutdown_signal() {
    let _ = tokio::signal::ctrl_c().await;
}
