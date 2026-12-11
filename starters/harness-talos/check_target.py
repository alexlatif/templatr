"""Read the target's Kubernetes identity and hosting prerequisites without changing it."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import uuid

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--kubeconfig", required=True, type=Path)
parser.add_argument("--cluster-uid", required=True, type=uuid.UUID, help="Reviewed kube-system namespace UID")
args = parser.parse_args()
profile = json.loads((Path(__file__).parent / "digitalocean/profile.json").read_text())

def get(*parts):
    cmd = ["kubectl", "--kubeconfig", str(args.kubeconfig.resolve(strict=True)), "--request-timeout=8s",
           "get", *parts, "-o", "json"]
    return json.loads(subprocess.check_output(cmd, timeout=15))

def require(condition, error):
    if not condition:
        sys.exit(error)

uid = get("namespace", "kube-system")["metadata"]["uid"]
require(uid == str(args.cluster_uid), "Cluster UID mismatch")
nodes = get("nodes")["items"]
require(nodes and all(n["status"]["nodeInfo"]["osImage"].startswith("Talos") and
        re.fullmatch(r"digitalocean://[0-9]+", n["spec"].get("providerID", "")) for n in nodes),
        "Expected Talos nodes with DigitalOcean provider identities")
ready = [n for n in nodes if not n["spec"].get("unschedulable") and
         any(c["type"] == "Ready" and c["status"] == "True" for c in n["status"]["conditions"])]
pools = {"controlplane": [], "services": [], "tenants": [], "ci": []}
for n in ready:
    labels = n["metadata"]["labels"]
    role = labels.get("node.neurali.ai/pool")
    if "node-role.kubernetes.io/control-plane" in labels:
        role = "controlplane"
    if role in pools:
        if role == "ci":
            require(labels.get("ci.neurali.ai/enabled") == "true", "CI worker lacks placement label")
        if role in ("ci", "tenants"):
            value = "ci" if role == "ci" else "tenant"
            require(any(t.get("key") == "node.neurali.ai/purpose" and t.get("value") == value and
                        t.get("effect") == "NoSchedule" for t in n["spec"].get("taints", [])),
                    "Dedicated worker lacks its role taint")
        pools[role].append(n["metadata"]["name"])
for role, minimum in profile["roles"].items():
    require(len(pools[role]) >= minimum, "Insufficient Ready " + role + " nodes")
storage = get("storageclass", profile["storageClass"])
require(storage["provisioner"] == "dobs.csi.digitalocean.com" and storage["reclaimPolicy"] == "Retain" and
        storage["volumeBindingMode"] == "WaitForFirstConsumer", "Retained DigitalOcean storage is unavailable")
for name in pools["services"] + pools["tenants"]:
    require(any(d["name"] == storage["provisioner"] for d in get("csinode", name)["spec"]["drivers"]),
            "CSI driver is missing on " + name)
require(get("ingressclass", profile["ingressClass"])["spec"]["controller"] == "traefik.io/ingress-controller",
        "Unexpected ingress controller")
daemon = get("daemonset", "cilium", "-n", "kube-system")["status"]
require(daemon.get("desiredNumberScheduled", 0) > 0 and daemon.get("numberReady") == daemon["desiredNumberScheduled"],
        "Cilium is not Ready on every desired node")
print(json.dumps({"cluster_uid": uid, "provider": "DigitalOcean", "ready_roles": pools,
                  "storage_class": storage["metadata"]["name"], "ingress_class": profile["ingressClass"]}, indent=2))
