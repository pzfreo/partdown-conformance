"""Audit the published case tree against the frozen live inventory and inputs."""

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import tarfile

from replay import lookup
from run import ROOT, inventory


def audit(suite):
    items = inventory(suite)
    history = ROOT / "observed/reports"
    with (history / "outcomes.csv").open(newline="") as f:
        expected = {
            r["id"]: {
                "id": r["id"],
                "category": r["category"],
                "excluded": r["reason"] if r["outcome"] == "excluded" else "",
            }
            for r in csv.DictReader(f)
        }
    if items != expected or set(items) != {p.name for p in (suite / "cases").iterdir()}:
        raise ValueError("case inventory differs from live selection")
    with tarfile.open(history / "inputs.tar.gz") as archive:
        sources = {Path(m.name).stem for m in archive}
    counts = Counter()
    used = set()
    additions = []
    for key, row in items.items():
        folder = suite / "cases" / key
        records = lookup(folder)
        steps = json.loads((folder / "index.json").read_text())["steps"]
        counts["requests"] += len(steps)
        counts["repeated"] += len(steps) - len(records)
        if row["excluded"] and steps:
            raise ValueError(key)
        files = set()
        for h, entry in records.items():
            if not re.fullmatch("[0-9a-f]{64}", h) or not re.fullmatch(
                "[a-z0-9_]+", entry["op"]
            ):
                raise ValueError(entry)
            if "unsupported" in entry:
                if not entry["unsupported"]:
                    raise ValueError(entry)
                counts["unsupported"] += 1
                continue
            name = entry["file"]
            if name != f"{len(files) + 1:02}-{entry['op']}.part":
                raise ValueError(name)
            data = (folder / name).read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            if sha not in sources:
                additions.append(f"{sha}  cases/{key}/{name}\n")
            if not data.startswith(b'partdown 2\npart "Benchmark" {\n'):
                raise ValueError(folder / name)
            used.add(sha)
            files.add(name)
        if {p.name for p in folder.iterdir()} != files | {"index.json"}:
            raise ValueError(folder)
        counts["files"] += len(files)
        counts["with programs"] += bool(files)
    if "".join(sorted(additions)) != (suite / "additions.sha256").read_text():
        raise ValueError(
            "programs outside the historical archive differ from the recording"
        )
    print(
        len(items),
        "cases",
        dict(counts),
        len(used),
        "distinct programs",
        len(sources - used),
        "unused archived sources",
    )


if __name__ == "__main__":
    audit(ROOT / "suite")
