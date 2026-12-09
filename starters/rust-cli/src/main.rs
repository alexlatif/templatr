use std::process::ExitCode;

fn main() -> ExitCode {
    let Some(value) = std::env::args().nth(1) else {
        eprintln!("Usage: starter-crate <label>");
        return ExitCode::from(2);
    };
    println!("{}", starter_crate::label(&value));
    ExitCode::SUCCESS
}
