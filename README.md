# Templatr

Fork and adapt verified starting repositories for web, mobile, desktop, batch and Rust projects. Templatr is the starter catalog for [Harness](https://harness.ragnarok.com/).

| Starter | Included |
| --- | --- |
| [Rust library](starters/rust-library) | A reusable crate and a Rust repo skill |
| [Rust CLI](starters/rust-cli) | A library-backed binary, executable tests, and a CLI skill |
| [Axum HTTP service](starters/rust-axum) | A router, HTTP contract tests, a service skill, and optional container and Kubernetes files |
| [Web](starters/web) | Browser source and a package lock |
| [Desktop](starters/desktop) | Desktop shell, renderer and verification scripts |
| [Mobile](starters/mobile) | Shared mobile entry point and package lock |
| [Python batch](starters/python-batch) | JSON Lines transformation and tests |

## Compose from buttons or a spec

Open **Projects → Use a template** in Harness. Choose the type of app, a language and the layers you want. Generate the spec to review the repository and name the project.

In the branch composer, choose **Web → Full stack** and compose the two sides in either order. The browser branch is **TypeScript → React → Vite**. Connect **Rust → Axum** or **Go → net/http** on the server branch. Ask Harness chat to add the API, or use `/compose rust axum` in a workspace without a model. Review the edit and choose **Apply to draft**. Click the **/api** connection to inspect its client, proxy, and handler. The [connected web spec](examples/connected-web.toml) uses `stack@3` and supports **Create & run** on a local owner workspace.

The earlier [examples](examples) replay with `stack@2`. Each is a complete, editable spec. Pick [Go HTTP](examples/web-service.toml), [Tkinter checklist](examples/desktop-checklist.toml), [SwiftUI counter](examples/mobile-counter.toml), [browser counter](examples/browser-counter.toml), or [scientific notebook](examples/science-notebook.toml).

```sh
harness template preview --config examples/web-service.toml
harness template init --config examples/web-service.toml --output ./web-service
(cd web-service && go test ./...)
```

## Use it in Harness

In a Harness build with **Code → Templates**, add an owned checkout of this repository as a Project and open **Templates**. Choose a starter, review its files and first check, then click **Use template**. Harness creates a local Git project and a **Verify the starter** Plan. A new workspace on a compatible build can also use its bundled Templater project when offline.

Harness resolves the committed [catalog](templater-library.toml) with its versioned built-in recipes. Every entry has an editable source tree under `starters/<id>/`. Optional files are carried into a generated project when their component is selected. Harness copies the container and Kubernetes files only when their components are selected.

## Make it yours

Fork the library in Harness for a private copy, or fork this repository on GitHub and add the fork as your own Project. Edit a starter in `starters/<id>/`. Use `templater-library.toml` to rename catalog entries or set their default components. Commit the changes before previewing. Harness reads the committed catalog and applies overrides to paths owned by the selected recipe. A preview is tied to that commit, so a newer commit requires a new preview.

In Harness builds with template authoring, **Code → Save as template** captures an existing Project's committed files and check into a private library. In **Templates**, **Add repo skill** commits a new skill and **Test starter** runs the selected composition in an isolated Strategy trial. The trial keeps its result with the template version.

Use Git to add another starter file or declare an optional component. For example, append this to the Rust CLI starter's catalog entry and put the files under `components/rust-cli/examples/`:

```toml
[[starters.extensions]]
id = "examples"
label = "Examples"
```

Generated projects record their source template commit and file hashes in `.harness/template.json`. Open **Template updates** in Code to review later changes from the source library. Harness carries upstream edits to untouched paths and reports paths that also changed in the project. Local generated repositories can apply the reviewed branch from Code.

Each Rust starter also runs independently:

```sh
for starter in rust-library rust-cli rust-axum; do
  (cd "starters/$starter" && cargo test --locked) || exit 1
done
```

The repository is MIT licensed. Keep the license notice with redistributed copies. [Harness docs](https://harness.ragnarok.com/) · [Harness Subscriptions](https://github.com/alexlatif/harness-subscriptions)
