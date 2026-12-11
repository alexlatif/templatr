"""Run as the runtime UID. The app receives only private subpath mounts."""
import os
from pathlib import Path
import shutil
import stat

os.umask(0o077)
uid = os.geteuid()
for root in (Path("/volume"), Path("/runtime-config")):
    private = root / "private"
    private.mkdir(mode=0o700, exist_ok=True)
    metadata = private.lstat()
    if not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != uid:
        raise SystemExit("Private mount belongs to another identity")
    private.chmod(0o700)

# Kubelet projects Secret keys as symlinks. Copy the projected regular bytes
# into the private in-memory directory as the process that will consume them.
for item in Path("/projected").iterdir():
    if item.name.startswith("."):
        continue
    if not item.is_file():
        raise SystemExit("Expected a flat projection of private files")
    out = Path("/runtime-config/private") / item.name
    with item.open("rb") as source, out.open("wb") as target:
        shutil.copyfileobj(source, target)
    out.chmod(0o600)
