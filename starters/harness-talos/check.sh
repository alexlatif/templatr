#!/bin/sh
set -eu
cd "$(dirname "$0")"
helm_bin=$(command -v helm || true)
if [ -z "$helm_bin" ]; then
    for candidate in /opt/homebrew/bin/helm /usr/local/bin/helm; do
        if [ -x "$candidate" ]; then helm_bin=$candidate; break; fi
    done
fi
[ -n "$helm_bin" ] || { echo "Install Helm to run the hosting check" >&2; exit 1; }
test -s ci/runner.values.yaml
test -s ci/ship.registry.toml
python3 protocol/verify.py self-test
"$helm_bin" lint hosting
ref=example.invalid/harness@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
"$helm_bin" template harness hosting -n harness-system \
    --set "runtime.enabled=true,runtime.controllerImage=$ref,runtime.fundsImage=$ref,runtime.controllerSecret=test-ctrl,runtime.fundsSecret=test-funds" \
    --set edge.enabled=true,edge.hostname=h.example.test,edge.tenantDomain=w.example.test,edge.tlsSecret=test-tls >/dev/null
if "$helm_bin" template harness hosting --set runtime.enabled=true,runtime.controllerImage=invalid:latest,runtime.fundsImage=invalid:latest >/dev/null 2>&1; then
    echo "Mutable runtime image unexpectedly rendered" >&2
    exit 1
fi
echo "Verified the private staging workload, TLS routes and CI component."
