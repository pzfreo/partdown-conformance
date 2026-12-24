"""Replay the frozen triples and advance only groups with three strict passes."""

import csv
import gzip
import io
import json
import os
import subprocess
import sys
import tarfile
from collections import Counter
from pathlib import Path
from trial import HERE, ROOT

sys.path.insert(0, str(ROOT / "observed"))
from report import checked  # noqa: E402
from examples import models  # noqa: E402
from worker import source  # noqa: E402
from families.junctions import convert  # noqa: E402


def plan():
    with (HERE / "inventory.csv").open() as f:
        rows = list(csv.DictReader(f))
    counts = Counter(r["family"] for r in rows)
    groups = dict(counts.most_common(3))
    picked = {
        r["id"]: r["family"] for r in rows if r["family"] in groups and r["sample"]
    }
    if Counter(picked.values()) != dict.fromkeys(groups, 3):
        raise ValueError("missing sample")
    return picked, {
        r["id"]: r["family"] for r in rows if r["family"] in groups and not r["sample"]
    }


def judge(root, group, ids):
    path = root / (group + ".ids")
    path.write_text("".join(i + "\n" for i in sorted(ids)))
    report = root / (group + ".json")
    subprocess.run(
        [
            ROOT / "original/target/release/partdown-original",
            ROOT.parent / "uppart/target/release/uppart",
            path,
            "4",
            report,
        ],
        check=True,
        cwd=ROOT,
        env=dict(
            os.environ,
            PARTDOWN_OBSERVED_SOURCES=str(root / "inputs"),
            PARTDOWN_FAMILY_PILOT="largest",
        ),
    )
    raw = json.loads(report.read_text())
    if (
        raw["suite"],
        raw["contract"],
        raw["tolerance"],
        raw["kernel"]["name"],
        raw["kernel"]["tolerance"],
    ) != ("3.1.1", "3.1.1", 1e-7, "partdown-observed", 1e-7):
        raise ValueError("wrong judge settings")
    if sorted(c["id"] for c in raw["cases"]) != sorted(ids):
        raise ValueError("wrong selection")
    print(group, Counter((ids[c["id"]], c["result"]) for c in raw["cases"]), flush=True)
    (root / "reports" / (group + ".json.gz")).write_bytes(
        gzip.compress(report.read_bytes(), mtime=0)
    )
    return raw["cases"]


def run(root, requests):
    if not __debug__ or any(
        os.getenv(k) == "1" for k in ("PARTDOWN_OCCT_POINTS", "UPPART_POINT_EDGES")
    ):
        raise ValueError("need native defaults and evidence checks")
    root = root.resolve()
    root.mkdir()
    reports = root / "reports"
    reports.mkdir()
    inputs = root / "inputs"
    inputs.mkdir()
    picked, remaining = plan()
    sample = judge(root, "sample", picked)
    strict = Counter(
        picked[c["id"]]
        for c in sample
        if c["outcome"] == "pass" and c["result"] == "1e-7"
    )
    extra = {i: k for i, k in remaining.items() if strict[k] == 3}
    other = judge(root, "remaining", extra) if extra else []
    with (reports / "outcomes.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "family", "id", "outcome", "result", "detail"])
        for c in sample + other:
            i = c["id"]
            w.writerow(
                [
                    "sample" if i in picked else "remaining",
                    picked.get(i) or extra[i],
                    i,
                    c["outcome"],
                    c["result"],
                    c.get("why")
                    or (
                        "unavailable operation for " + c["test"]
                        if c["outcome"] == "unsupported"
                        else ""
                    ),
                ]
            )
    passed = {c["id"] for c in sample + other if c["outcome"] == "pass"}
    with requests.open() as src, (reports / "matches.csv").open("w") as dst:
        w = csv.writer(dst, lineterminator="\n")
        w.writerow(["id", "role", "source"])
        for c in map(json.loads, src):
            if c["id"] not in passed:
                continue
            passed.remove(c["id"])
            roles = []
            for role, request in models(c):
                data = source(convert(request)).encode()
                key = checked(data) + ".part"
                if (inputs / key).read_bytes() != data:
                    raise ValueError(c["id"])
                w.writerow([c["id"], role, key])
                roles.append(role)
            if roles != ["a"] + [
                f"edit-{i + 1}" for i in range(len(c["chain"] or [c["feature"]]))
            ]:
                raise ValueError("unmatched edit")
        if passed:
            raise ValueError("missing requests")
    with (
        gzip.GzipFile(reports / "inputs.tar.gz", "wb", mtime=0) as dst,
        tarfile.open(fileobj=dst, mode="w") as archive,
    ):
        for path in sorted(inputs.glob("*.part")):
            data = path.read_bytes()
            if path.stem != checked(data):
                raise ValueError(path)
            entry = tarfile.TarInfo(path.name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
