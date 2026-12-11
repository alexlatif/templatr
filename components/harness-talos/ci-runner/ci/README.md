# Dedicated Harness source runner

The hosting starter includes this component by default. It describes the repository-scoped `ci-harness` lane on the existing Talos CI nodes. Ship creates a fresh uncredentialed Pod for each native check. The small resource envelope is for the generated hosting project. Full Rust release qualification still follows Harness's source and artifact qualification contract.

Copy `runner.values.yaml` to the Platform path in `ship.registry.toml` and integrate that registration into the reviewed Ship registry. Set the target to an absolute DigitalOcean kubeconfig path and the independently verified kube-system UID. Keep that target on the registration even when the operator's default context points elsewhere. The native check reads the registered values directly. An ARC listener is only needed if a separate Actions consumer is explicitly commissioned. The source Job receives neither Kubernetes credentials nor ARC registration credentials.

From a committed generated project, run the approved program from an independently reviewed checkout. The registry must point to the reviewed Platform revision containing the runner values.

```sh
set -eu
archive=$(mktemp)
trap 'rm -f "$archive"' EXIT
git archive --format=tar HEAD > "$archive"
digest=$(shasum -a 256 "$archive" | cut -d' ' -f1)
"$SHIP" --registry "$SHIP_REGISTRY" scale-set check ci-harness \
  --source-digest "$digest" --program "$REVIEWED_PROGRAM" < "$archive"
```

Record the Ship receipt with the source and program digests, runner set, image, Job and Pod UIDs, node and exit result. Each native check allocates a separate bounded Job. ARC's `maxRunners` applies only to its listener.
