---
name: rust-cli
description: Change Rust CLI arguments, output, or exit codes with executable-level verification.
---

Keep argument handling and rendering in the binary and the operation in the library. Send results to stdout and diagnostics to stderr. Preserve exit codes and machine-readable output contracts on existing commands.

Use integration tests that execute the binary and assert stdout, stderr, and the exit status. Include malformed input and verify it produces no success output. Run `cargo test --locked`.
