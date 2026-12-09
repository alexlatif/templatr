use axum::{Router, routing::get};

pub fn app() -> Router {
    Router::new().route("/healthz", get(|| async { "ok\n" }))
}
