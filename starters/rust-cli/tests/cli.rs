use std::process::Command;

#[test]
fn prints_a_trimmed_label() {
    let output = Command::new(env!("CARGO_BIN_EXE_starter-crate"))
        .arg("  example  ")
        .output()
        .unwrap();
    assert!(output.status.success());
    assert_eq!(output.stdout, b"example\n");
    assert!(output.stderr.is_empty());
}

#[test]
fn missing_input_uses_stderr_and_returns_usage_status() {
    let output = Command::new(env!("CARGO_BIN_EXE_starter-crate"))
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(2));
    assert!(output.stdout.is_empty());
    assert!(output.stderr.starts_with(b"Usage:"));
}
