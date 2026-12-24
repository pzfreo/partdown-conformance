"""Probe the 12 negative requests individually without assigning any verdict."""

import csv
import json
from pathlib import Path
import sys
import tempfile
from trial import HERE, ROOT

sys.path.insert(0, str(ROOT / "observed"))
from examples import apply  # noqa: E402
from worker import run, Gap, rules  # noqa: E402
from families.models import reduce_request  # noqa: E402


def probe(requests, path, cli):
    with (HERE / "inventory.csv").open() as f:
        ids = {
            r["id"]
            for r in csv.DictReader(f)
            if r["sample"] and r["baseline"] == "excluded" and r["category"] != "step"
        }
    with requests.open() as f:
        cases = [c for c in map(json.loads, f) if c["id"] in ids]
    if len(cases) != 12 or {c["id"] for c in cases} != ids:
        raise ValueError("incomplete rejection probes")
    with tempfile.TemporaryDirectory() as tmp, path.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "stage", "diagnostic"])
        for i, c in enumerate(cases):
            request = c["a"]
            try:
                for feature in c["chain"] or ([c["feature"]] if c["feature"] else []):
                    request = apply(request, feature)
                reply = run(request, cli, Path(tmp), i, reduce_request)
            except (Gap, rules.Gap) as e:
                reply = {"unsupported": str(e)}
            if "path" in reply:
                writer.writerow([c["id"], "built", "native build accepted"])
            else:
                writer.writerow([c["id"], *next(iter(reply.items()))])


if __name__ == "__main__":
    probe(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        str(ROOT.parent / "uppart/target/release/uppart"),
    )
