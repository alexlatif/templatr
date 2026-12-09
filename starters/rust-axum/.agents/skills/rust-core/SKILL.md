---
name: rust-core
description: Change a Rust library or domain implementation while preserving its public API and tested behavior.
---

Keep domain logic independent of the CLI and HTTP adapters. Expose the smallest public API and express recoverable failures with typed results. Keep real examples next to public types and functions.

Before editing, identify the public inputs and outputs affected. Add a regression at that boundary for the corrected behavior and keep the error case covered. Run `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`, and `cargo test --locked`. Run the focused test first on a large repo.
