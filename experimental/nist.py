"""Restore unmodified NIST dependencies from the pinned upstream fetch."""

from pathlib import Path
import hashlib
import json
import sys


def restore(root, nist):
    listed = set(json.loads((nist / "validation.json").read_text()))
    for row in json.loads((root / "index.json").read_text()):
        if not row["id"].startswith("step-nist-"):
            continue
        name = row["source"]
        listed.remove(name)
        data = (nist / name).read_bytes()
        path = "exchange/" + row["id"] + ".step"
        if row["dependency"] != {path: hashlib.sha256(data).hexdigest()}:
            raise ValueError(name)
        target = root / path
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError(target)
        else:
            target.write_bytes(data)
    if listed:
        raise ValueError(listed)


if __name__ == "__main__":
    restore(Path(sys.argv[1]), Path("upstream/nist"))
