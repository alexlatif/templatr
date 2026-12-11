"""Generate private Talos user-data files without contacting a cloud provider."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
profile = json.loads((ROOT / "profile.json").read_text())
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--api", required=True, help="HTTPS endpoint of the Kubernetes API load balancer")
parser.add_argument("--secrets", required=True, type=Path, help="Private Talos secrets for this cluster")
parser.add_argument("--output", required=True, type=Path, help="New private output directory")
args = parser.parse_args()
endpoint = urlparse(args.api)
if (endpoint.scheme != "https" or not endpoint.hostname or endpoint.username or endpoint.password
        or endpoint.query or endpoint.fragment or endpoint.path not in ("", "/")
        or endpoint.port not in (443, None)):
    parser.error("Use an HTTPS API endpoint on the load balancer's TCP port 443")
if not args.secrets.is_file() or args.secrets.stat().st_mode & 0o077:
    parser.error("Use a private Talos secrets file (0600)")
if args.output.exists() or args.output.is_symlink():
    parser.error("The output must be a new directory")
os.umask(0o077)
# Keep partial configurations private. Publish only after every role validates.
with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
    staging = Path(temp) / "generated"
    staging.mkdir(mode=0o700)
    for role, kind in [("controlplane", "controlplane"), ("services", "worker"),
                       ("tenants", "worker"), ("ci", "worker"), ("talosconfig", "talosconfig")]:
        path = staging / (role if kind == "talosconfig" else role + ".yaml")
        cmd = ["talosctl", "gen", "config", profile["name"], args.api,
               "--talos-version", profile["talos"], "--kubernetes-version", profile["kubernetes"],
               "--install-image", "ghcr.io/siderolabs/installer:" + profile["talos"],
               "--with-secrets", str(args.secrets), "--with-docs=false", "--with-examples=false",
               "--config-patch", "@" + str(ROOT / "cloud.yaml"), "--output-types", kind,
               "--output", str(path)]
        if kind == "worker":
            cmd.extend(["--config-patch-worker", "@" + str(ROOT / (role + ".yaml"))])
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        path.chmod(0o600)
        if kind != "talosconfig":
            subprocess.run(["talosctl", "validate", "--mode", "cloud", "--config", str(path)], check=True)
    staging.rename(args.output)
