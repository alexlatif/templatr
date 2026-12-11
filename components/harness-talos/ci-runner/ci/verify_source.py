"""Trusted Ship check program. Input is a plain git archive of the generated project."""
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

LIMIT = 16 * 1024 * 1024
source = sys.stdin.buffer.read(LIMIT + 1)
if len(source) > LIMIT or hashlib.sha256(source).hexdigest() != os.environ["SHIP_CI_SOURCE_DIGEST"]:
    sys.exit("Source archive size or digest mismatch")

with tempfile.TemporaryDirectory() as workspace, tarfile.open(fileobj=io.BytesIO(source), mode="r:") as archive:
    root = Path(workspace)
    seen = set()
    for member in archive:
        path = Path(member.name)
        if path.is_absolute() or ".." in path.parts or path in seen or len(seen) >= 800:
            sys.exit("Unexpected archive path")
        seen.add(path)
        destination = root / path
        if member.isdir():
            destination.mkdir(parents=True, exist_ok=True)
        elif member.isfile() and member.size <= LIMIT:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as target:
                target.write(archive.extractfile(member).read())
        else:
            sys.exit("Unexpected archive entry")
    subprocess.run([sys.executable, "verify.py"], cwd=root, check=True, timeout=120)
