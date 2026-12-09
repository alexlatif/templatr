/// Removes surrounding whitespace from a label.
///
/// ```
/// assert_eq!(starter_crate::label("  Example  "), "Example");
/// ```
pub fn label(value: &str) -> &str {
    value.trim()
}
