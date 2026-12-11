# Hosted Harness on DigitalOcean Talos

This Harness starter prepares the cluster bindings for a full hosted installation. It generates Talos configurations for Droplets, a retained CSI storage class, controller and tenant TLS routes, three state claims, and a dedicated source-CI registration. It also checks the identity of a commissioned cluster before the operator binds the runner to it.

**Release status.** The current Harness distribution runs its workspace broker and compute supervisor against a Linux host. The Kubernetes tenant backend, its isolated execution jobs and its qualified OCI release do not yet exist in the reviewed sources. The Helm chart can start the real controller and funds authority in a single-writer staging Pod. It also provisions retained claims and optional ingress. Enabling ingress requires a separately qualified `harness-edge` Service in the same namespace. The native production rollout remains a separate Ship target.

## Build the cluster configuration

The profile uses Amsterdam (`ams3`) to match the existing hosted service, three control-plane Droplets, and separate service, tenant and CI workers. One worker per role is the staging minimum. Size or replicate the workers from actual GUI, compute and storage measurements. The topology and versions live in `digitalocean/profile.json`. Talos v1.13.7 and Kubernetes v1.35.4 reflect versions observed on the reference cluster.

Import the version-matched Image Factory `digital-ocean-amd64.raw.gz` into the selected DO region and verify its immutable source. Keep all nodes in the intended VPC. Create a distinct TCP load balancer for the Kubernetes API, forwarding 443 to port 6443 on control-plane nodes. Limit Talos and Kubernetes management access to the operator network. Keep the public application listener on its own load balancer. [SideroLabs DigitalOcean installation](https://docs.siderolabs.com/talos/v1.14/platform-specific-installations/cloud-platforms/digitalocean)

For a new cluster, generate its secrets once in private storage. Render every role from the same bundle. Keep the generated machine configs and talosconfig in that storage. For an existing cluster, use its escrowed bundle and established lifecycle.

```sh
umask 077
mkdir -p private
talosctl gen secrets --talos-version v1.13.7 -o private/secrets.yaml
python3 digitalocean/render.py --api https://api.example.test:443 \
  --secrets private/secrets.yaml --output private/roles
```

Supply the role-specific YAML as private user data when commissioning the corresponding Droplet. Bootstrap etcd once on the first new control-plane node, retrieve its kubeconfig, and record the kube-system namespace UID independently. Install the DO cloud-controller-manager to initialize the external cloud provider, the DO CSI driver, Cilium and Traefik through the reviewed platform delivery process. The Cilium values use Talos KubePrism, host cgroup v2 and Kubernetes node PodCIDRs. The CI worker and tenant worker each carry a dedicated scheduling taint. Platform daemonsets that serve those workers need the corresponding tolerations. [DigitalOcean CSI](https://github.com/digitalocean/csi-digitalocean)

## Bind storage, routing and CI

Integrate the manifests under `platform/` into the DO platform target. The `harness-do-retain` storage class defers binding until a consumer is scheduled. Ship owns releases. The Helm chart defaults to storage only. Bind its route values after the target gateway serves the controller and tenant hosts and the referenced TLS Secret covers both. The wildcard certificate needs DNS validation or an existing equivalent certificate. Every tenant routes through the controller's authenticated routing decision.

```sh
python3 verify.py
python3 check_target.py --kubeconfig "$DO_KUBECONFIG" --cluster-uid "$DO_CLUSTER_UID"
helm template harness hosting -n harness-system
```

`verify.py` requires Python 3, PyYAML and Helm. The dedicated CI image carries all three. `ci/README.md` describes Git archive verification using Ship's native source check. A resource declaration is ready for qualification once the target profile, runner image and program are reviewed. Keep the completed Job/Pod receipt with the exact source digest.

## Exercise the controller and funds staging Pod

Use the prepared Linux controller bundle and the independently qualified funds executable. Populate the two build contexts in `images/Dockerfile` from their digest-verified artifacts. Ship builds the `controller` and `funds` targets against a pinned compatible runtime base. Bind the resulting immutable OCI image references to `runtime.controllerImage` and `runtime.fundsImage`.

Supply two separately versioned Secrets. Controller needs `identity.json` with `public_url=http://127.0.0.1:4390`, `internal_url=http://127.0.0.1:4391` and `identity_credential_file=/etc/harness-private/identity.key`, plus `identity.key`. Funds needs `authority.json`, its session key, a copy of the bridge credential, a public watch descriptor and any additional private files its configuration references. Set the authority root beneath `/var/lib/harness-authority`, the respective listener addresses to `127.0.0.1:4390` and `127.0.0.1:4391`, and its private paths beneath `/etc/harness-private`. Start with a new test-only ledger and test-network configuration. Register explicit egress for approved DNS, RPC and managed-model destinations before qualifying funds operations. Use a new Secret name for rotation so Ship can roll the staged configuration.

With both Secret names set in values, enable `runtime.enabled`. Each container mounts only its own PVC and a private in-memory copy of its configuration. The Pod uses `Recreate` and checks readiness through the real loopback listeners. A staging operator can port-forward 4177 on this Pod and open the GUI locally. An HTTPS ingress requires the separate host-validating edge gateway. Broker allocation and tenant execution remain gated on the native port described below.

## Full hosted release contract

| Component | Talos placement and state | Required behavior for release |
| --- | --- | --- |
| Controller and browser ingress | Service worker, single active controller, retained controller PVC, TLS at Traefik | Start the qualified controller using `harness serve --dev`, its bundled web tree and private state directory. A same-pod gateway preserves the public Host for controller auth, validates the host or tenant suffix and forwards to loopback 4177. Public traffic cannot select the owner-enrolment loopback host. |
| Funds authority | Separate process, UID, configuration and retained funds PVC. The controller and authority share a Pod network namespace to preserve their loopback bridge | Run `harness-authority check --config` on a restored test ledger, then `serve --config`. Only its public API can be routed. The private identity listener, provider credentials and signing files stay inside the trusted service boundary. Restore with an independently held backup key. |
| Broker | Trusted control service with a separate durable registry claim | Preserve account, workspace and generation bindings, revocation and idempotent retry. Replace Linux user/systemd allocation with reconciliation of per-tenant Pods and PVCs. The controller currently checks Unix socket ownership before each routing handoff. A network transport needs authenticated workload identity and route-generation checks before it can replace that path. |
| Tenant workspaces | Dedicated worker pool and one retained PVC per workspace, one active writer | Restrict the backend's creation rights to the tenant namespace. Bind tenant state and the controller-signed ticket to the same account, workspace and generation. Apply explicit per-workspace isolation and bounded egress. Tenant Pods receive no Kubernetes API token, provider keys or ledger storage. |
| Task checks and settlement | Bounded Jobs on an isolated execution profile | Preserve admitted profile and input digests, egress policy, metering, cancellation, hold, settlement and replay. A generic Kubernetes Job cannot establish the existing gVisor execution contract. |
| CI | Dedicated `ci-harness` on the DO CI worker | Verify portal template composition and artifact digests using an uncredentialed Pod. Capture the Ship receipt before enabling a required source check. |

The default-deny policies are the start of the platform binding. The backend delivery must supply and test its explicit ingress and egress rules. For private filesystem inputs, stage regular files with the consuming UID and expected modes. Native credentials checks reject unsafe ancestors and symlink-based projections. Source and operational contracts are in Harness's `workspace_broker.rs`, `http/shared_workspace_http.rs`, `docs/shared-compute-pool.md` and `docs/account-funds.md`, and Ship's `docs/harness-native-release.md`.

## Catalog access and usage

The generated Project includes [two reusable Harness check Metas and a staging capture tool](protocol/README.md). Use them to qualify public, private and shared releases and verify replayable usage receipts on the candidate controller.

## GUI qualification

Use disposable staging accounts A and B on the candidate. Start at one browser tab, then three concurrent tabs per wave. Record the click or reload timestamp, the first visible data-bearing control, failures and cold starts separately. Stop a wave on a failed readiness check. Verify public sign-in, a provisioned tenant entering its own workspace, opening Strategy and Agents, and creating a project from a starter. Check a second tenant in an independent signed-in session. Confirm account-specific access and a bounded test-funded Plan's reservation, settlement and replay in the ledger. Repeat the workload after replacing the controller Pod and one tenant Pod. Retain the serving image identity, workspace and Job identities and browser samples in the release evidence. Production funds, public DNS cutover and cloud purchases require their own operator decisions.
