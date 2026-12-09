# Templatr

Fork and adapt verified starting repositories for Rust libraries, command-line tools, and Axum services. Templatr is the starter catalog for [Harness](https://harness.ragnarok.com/).

| Starter | Included |
| --- | --- |
| [Rust library](starters/rust-library) | A reusable crate and a Rust repo skill |
| [Rust CLI](starters/rust-cli) | A library-backed binary, executable tests, and a CLI skill |
| [Rust + Axum](starters/rust-axum) | A router, HTTP contract tests, a service skill, and optional container and Kubernetes files |

## Use it in Harness

In a Harness build with **Code → Templates**, add an owned checkout of this repository as a Project and open **Templates**. Choose a starter, review its files and first check, then click **Use template**. Harness creates a local Git project and a **Verify the starter** Plan. A new workspace on a compatible build can also use its bundled Templater project when offline.

Harness resolves the committed [catalog](templater-library.toml) with its versioned built-in recipes. The Python, Web, Mobile, and Desktop entries reference those recipes. The starter directories here contain the Rust source and skills. Harness copies the container and Kubernetes files only when their components are selected.

## Make it yours

Fork the library in Harness for a private copy, or fork this repository on GitHub and add the fork as your own Project. Edit a Rust starter in `starters/<id>/`. Use `templater-library.toml` to rename catalog entries or set their default components. Commit the changes before previewing. Harness reads the committed catalog and applies overrides to paths owned by the selected recipe. A preview is tied to that commit, so a newer commit requires a new preview.

Try editing `starters/rust-cli/.agents/skills/rust-cli/SKILL.md` to spell out your CLI conventions. Commit it, generate a Rust CLI project, and open the same path in the generated project. The project keeps its original template commit and file hashes in `.harness/template.json`.

Each Rust starter also runs independently:

```sh
for starter in rust-library rust-cli rust-axum; do
  (cd "starters/$starter" && cargo test --locked) || exit 1
done
```

The repository is MIT licensed. Keep the license notice with redistributed copies. [Harness docs](https://harness.ragnarok.com/) · [Harness Subscriptions](https://github.com/alexlatif/harness-subscriptions)
