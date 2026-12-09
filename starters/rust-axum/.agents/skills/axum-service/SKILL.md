---
name: axum-service
description: Change a Rust Axum route, handler, status code, or HTTP contract.
---

Keep router construction independent of the listening socket; construct the router in tests and send it real HTTP requests using `tower::ServiceExt`. Keep domain logic outside handlers as it grows.

Capture the method, status, and response contract for success and failure. Preserve `/healthz` for the runner and configure the bind address through `LISTEN_ADDR`. Run `cargo test --locked` before handing off.
