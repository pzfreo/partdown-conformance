"""Preserve the complete original report and audit every emitted Partdown source."""

import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
import io
import tarfile
from pathlib import Path

from run import ROOT, inventory
from examples import index
from worker import validate


def checked(data):
    if not __debug__:
        raise RuntimeError("enable assertions for the evidence validator")
    text = data.decode()
    if not text.startswith('partdown 2\npart "Benchmark" {\n'):
        raise ValueError("unexpected document")
    validate(text)
    return sha256(data).hexdigest()


def pack(run, reports, requests):
    reports.mkdir()
    index(requests, run / "inputs", reports / "matches.csv")
    raw = (run / "judge.json").read_bytes()
    verdicts(json.loads(raw))
    (reports / "judge.json.gz").write_bytes(gzip.compress(raw, mtime=0))
    with (
        gzip.GzipFile(reports / "inputs.tar.gz", "wb", mtime=0, compresslevel=6) as dst,
        tarfile.open(fileobj=dst, mode="w") as archive,
    ):
        for path in sorted((run / "inputs").glob("*.part")):
            data = path.read_bytes()
            if path.stem != checked(data):
                raise ValueError(path)
            entry = tarfile.TarInfo(path.name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))


def verdicts(report):
    categories, skipped = inventory()
    if (
        report["suite"],
        report["contract"],
        report["tolerance"],
        report["kernel"]["name"],
        report["kernel"]["tolerance"],
    ) != ("3.1.1", "3.1.1", 1e-7, "partdown-observed", 1e-7):
        raise ValueError("unexpected judge, adapter or tolerance")
    cases = report["cases"]
    if sorted(c["id"] for c in cases) != sorted(categories.keys() - skipped.keys()):
        raise ValueError("incomplete or duplicate live IDs")
    rows = []
    for c in cases:
        outcome = c["outcome"]
        if outcome not in {
            "pass",
            "unsupported",
            "fail",
            "refused",
            "crash",
            "timeout",
        }:
            raise ValueError(outcome)
        why = c.get("why") or c.get("error") or ""
        if outcome == "pass" and c["result"] == "refused-as-allowed":
            why = next(t["detail"] for t in c["checks"] if t["clause"] == "B18")
        if outcome == "unsupported" and not why:
            why = "unavailable operation for " + c["test"]
        rows.append((c["id"], categories[c["id"]], outcome, c["result"], why))
    rows.extend(
        (i, categories[i], "excluded", "", reason) for i, reason in skipped.items()
    )
    return sorted(rows)


def audit(reports, output):
    seen = set()
    with tarfile.open(reports / "inputs.tar.gz") as archive:
        for entry in archive:
            if (
                not entry.isfile()
                or entry.name in seen
                or entry.name != checked(archive.extractfile(entry).read()) + ".part"
            ):
                raise ValueError("duplicate or mismatched source")
            seen.add(entry.name)
    if not seen:
        raise ValueError("no archived inputs")
    with gzip.open(reports / "judge.json.gz", "rt") as f:
        rows = verdicts(json.load(f))
    print(len(seen), "distinct inputs")
    with (ROOT / "coverage.tsv").open() as f:
        missing = {
            r["id"] for r in csv.DictReader(f, delimiter="\t") if not r["programs"]
        }
    examples = {
        r["id"]: r["stem"] + ".part"
        for r in json.loads((ROOT / "examples/manifest.json").read_text())["entries"]
    }
    if (
        len(examples) != 387
        or len(missing) != 3150
        or not examples.keys() <= {r[0] for r in rows} - missing
    ):
        raise ValueError("unexpected shared or frozen inventory")
    matches = Counter()
    keys = set()
    judged = {r[0] for r in rows if r[2] != "excluded"}
    with (reports / "matches.csv").open() as f:
        for m in csv.DictReader(f):
            key = (m["id"], m["role"])
            if key in keys or m["id"] not in judged or m["source"] not in seen:
                raise ValueError("invalid input link")
            keys.add(key)
            matches[m["id"]] += 1
    print(
        len(matches),
        "IDs with matching sources",
        sum(1 for r in rows if r[2] == "pass" and r[0] not in matches),
        "passes without links",
    )
    with output.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "id",
                "category",
                "inventory",
                "shared_example",
                "matched_roles",
                "outcome",
                "result",
                "reason",
            ]
        )
        for key, category, outcome, result, reason in rows:
            w.writerow(
                [
                    key,
                    category,
                    "previously unmapped" if key in missing else "frozen",
                    examples.get(key, ""),
                    matches[key],
                    outcome,
                    result,
                    reason,
                ]
            )
    for k in sorted({r[1] for r in rows}):
        group = [r for r in rows if r[1] == k]
        print(k, len(group), Counter(r[2] for r in group))
    for name, group in [
        ("Total", rows),
        ("Shared", [r for r in rows if r[0] in examples]),
        ("Previously unmapped", [r for r in rows if r[0] in missing]),
    ]:
        print(
            name,
            len(group),
            Counter(r[2] for r in group),
            Counter(r[3] for r in group if r[2] == "pass"),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reports", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--pack", type=Path, metavar="RUN")
    p.add_argument("--requests", type=Path)
    a = p.parse_args()
    if a.pack:
        if not a.requests:
            p.error("--pack needs --requests")
        pack(a.pack, a.reports, a.requests)
    audit(a.reports, a.output)
