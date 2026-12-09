# HTTP service

Run `cargo run --locked`, then open `http://127.0.0.1:8080/healthz`. Run `cargo test --locked` to verify the response contract.

Set `LISTEN_ADDR` to configure the bind address. Add domain behavior in the library and keep request parsing, authorization and persistence as explicit adapters.
