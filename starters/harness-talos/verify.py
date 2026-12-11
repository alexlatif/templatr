"""Check the generated hosting project offline. Requires Helm, Python and PyYAML."""
import json
from pathlib import Path
import re
import subprocess
import sys
import yaml

ROOT = Path(__file__).resolve().parent

def require(condition, message):
    if not condition:
        sys.exit(message)

def load_yaml(path):
    return yaml.safe_load((ROOT / path).read_text())

def render(*overrides):
    command = ["helm", "template", "harness", str(ROOT / "hosting"), "--namespace", "harness-system"]
    return list(yaml.safe_load_all(subprocess.check_output(command + list(overrides), text=True)))

subprocess.run([sys.executable, str(ROOT / "protocol/verify.py"), "self-test"], check=True)
profile = json.loads((ROOT / "digitalocean/profile.json").read_text())
storage = load_yaml("platform/storage.yaml")
require(storage["provisioner"] == "dobs.csi.digitalocean.com" and storage["reclaimPolicy"] == "Retain"
        and storage["volumeBindingMode"] == "WaitForFirstConsumer", "Incorrect DigitalOcean state storage")
require(load_yaml("digitalocean/cloud.yaml")["cluster"]["network"]["cni"]["name"] == "none",
        "Talos CNI conflicts with Cilium")
runner = load_yaml("ci/runner.values.yaml")
pod = runner["template"]["spec"]
container = pod["containers"][0]
require(runner["githubConfigUrl"] == "https://github.com/alexlatif/harness" and
        runner["runnerScaleSetName"] == "ci-harness" and runner["minRunners"] == 0
        and runner["maxRunners"] == 1, "Incorrect dedicated CI registration")
require(pod["automountServiceAccountToken"] is False and
        pod["nodeSelector"] == {"ci.neurali.ai/enabled": "true"} and
        re.fullmatch(r".+@sha256:[0-9a-f]{64}", container["image"]) and
        container["securityContext"]["allowPrivilegeEscalation"] is False,
        "Expected an isolated, immutable CI runner")
require(pod["nodeSelector"].items() <= load_yaml("digitalocean/ci.yaml")["machine"]["nodeLabels"].items(),
        "Dedicated worker labels do not match the runner")
claims = render()
require({item["metadata"]["name"] for item in claims} ==
        {"harness-controller", "harness-broker", "harness-funds"}, "Unexpected default resources")
for claim in claims:
    require(claim["kind"] == "PersistentVolumeClaim" and
            claim["spec"]["storageClassName"] == profile["storageClass"] == storage["metadata"]["name"]
            and claim["spec"]["accessModes"] == ["ReadWriteOnce"]
            and claim["metadata"]["annotations"]["helm.sh/resource-policy"] == "keep", "Invalid retained claim")
opened = render("--set", "edge.enabled=true,edge.hostname=h.example.test,edge.tenantDomain=w.example.test,edge.tlsSecret=staging-tls")
ingress, = [item["spec"] for item in opened if item["kind"] == "Ingress"]
hosts = {"h.example.test", "*.w.example.test"}
require(ingress["ingressClassName"] == "traefik" and set(ingress["tls"][0]["hosts"]) == hosts
        and {rule["host"] for rule in ingress["rules"]} == hosts, "Controller and tenant TLS routes disagree")
for rule in ingress["rules"]:
    paths = rule["http"]["paths"]
    require(len(paths) == 1 and paths[0]["backend"]["service"] ==
            {"name": "harness-edge", "port": {"number": 8080}}, "Unexpected public upstream")
for namespace, filename in [("tenants", "tenant-default-deny.yaml"), ("system", "system-default-deny.yaml")]:
    policy = load_yaml("platform/" + filename)
    require(policy["metadata"]["namespace"] == "harness-" + namespace and
            policy["spec"] == {"podSelector": {}, "policyTypes": ["Ingress", "Egress"]},
            "Unexpected namespace policy")
fixture = "example.invalid/harness@sha256:" + "a" * 64
settings = ("runtime.enabled=true,runtime.controllerImage=" + fixture + ",runtime.fundsImage=" + fixture
            + ",runtime.controllerSecret=controller-test,runtime.fundsSecret=funds-test")
resources = render("--set", settings)
deployment, = [item["spec"] for item in resources if item["kind"] == "Deployment"]
pod = deployment["template"]["spec"]
require(deployment["replicas"] == 1 and deployment["strategy"]["type"] == "Recreate" and
        pod["automountServiceAccountToken"] is False, "Unsafe stateful staging Pod")
for c in pod["containers"]:
    name = c["name"]
    mounts = {v["name"] for v in c["volumeMounts"]}
    require(mounts == {name + "-private", name + "-state", name + "-tmp"} and
            c["image"] == fixture and "exec" in c["readinessProbe"], "Incorrect state or secret boundary")
require(pod["containers"][0]["command"][1:3] == ["serve", "--dev"] and
        pod["containers"][1]["command"][1:3] == ["serve", "--config"], "Unknown runtime entry point")
print("PASS: DigitalOcean storage, Talos placement, CI registration, TLS routes and controller/funds Pod")
