#!/usr/bin/env python3
"""Run Springcraft with a driver that builds standalone Partdown files."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import tomllib

from compare import OUTCOMES
from protocol import save

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "original/target/release/partdown-original"
FIELDS = ("id", "category", "outcome", "result", "reason")


def inventory(suite):
    with (suite / "inventory.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    items = {r["id"]: r for r in rows}
    if (
        len(rows) != 5217
        or len(items) != 5217
        or sum(bool(r["excluded"]) for r in rows) != 428
        or any(Path(k).name != k or not k or k == ".." for k in items)
    ):
        raise ValueError("invalid seed-1 inventory")
    return items


def version(command):
    try:
        p = subprocess.run(
            [*command, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        )
        if p.stdout.strip() and not p.stdout.lstrip().startswith("{"):
            return p.stdout.strip()
    except (subprocess.SubprocessError, OSError):
        pass
    # Drivers need only implement the two-argument build protocol.
    return "unreported"


def revision(path):
    p = subprocess.run(
        ["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True
    )
    return p.stdout.strip() or "unversioned"


def fingerprint(suite):
    h = hashlib.sha256()
    for path in [suite / "inventory.csv", *sorted((suite / "cases").glob("*/*"))]:
        if path.is_file():
            h.update(str(path.relative_to(suite)).encode() + b"\0")
            h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def metadata(suite, command, compiler_version, timeout, mode):
    packages = tomllib.loads((ROOT / "original/Cargo.lock").read_text())["package"]
    versions = {p["name"]: p["version"] for p in packages}
    return dict(
        springcraft=versions["brep-conformance"],
        quiddity=versions["quiddity"],
        compiler=compiler_version or version(command),
        suite_commit=revision(suite),
        suite_sha256=fingerprint(suite) if mode == "replay" else None,
        seed=1,
        tolerance=1e-7,
        driver=command,
        driver_sha256=hashlib.sha256(
            Path(shutil.which(command[0])).read_bytes()
        ).hexdigest(),
        timeout=timeout,
        mode=mode,
    )


def verdict(case):
    outcome = case["outcome"]
    if outcome not in OUTCOMES or outcome == "excluded":
        raise ValueError(outcome)
    why = case.get("why") or case.get("error") or ""
    if outcome == "pass" and case["result"] == "refused-as-allowed":
        why = next(t["detail"] for t in case["checks"] if t["clause"] == "B18")
    if outcome == "unsupported" and not why:
        why = "unavailable operation for " + case["test"]
    return outcome, case["result"], why


def check_report(report, order, ids, springcraft):
    if (
        report["suite"],
        report["contract"],
        report["kernel"]["name"],
        report["kernel"]["tolerance"],
        report["tolerance"],
    ) != (springcraft, springcraft, "partdown-observed", 1e-7, 1e-7):
        raise ValueError("wrong judge, kernel or tolerance")
    if sorted(order) != sorted(ids) or order != [c["id"] for c in report["cases"]]:
        raise ValueError("judge and worker order disagree")
    return {c["id"]: verdict(c) for c in report["cases"]}


def batch(ids, env, argument, springcraft, out):
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        d = Path(tmp)
        (d / "ids").write_text("\n".join(ids) + "\n")
        p = subprocess.run(
            [ADAPTER, argument, d / "ids", "1", d / "report"],
            cwd=ROOT,
            env=dict(env, PARTDOWN_RECEIPT=str(d / "receipt")),
            capture_output=True,
        )
        if p.returncode == 0 and (d / "receipt").exists():
            report = json.loads((d / "report").read_text())
            return check_report(
                report, json.loads((d / "receipt").read_text()), ids, springcraft
            )
        reason = (
            p.stderr.decode(errors="replace")[-1000:]
            or "judge stopped without a reset receipt"
        )
        if env["PARTDOWN_SUITE_MODE"] == "record" or p.returncode == 1:
            raise RuntimeError(reason)
    # A process abort can destroy a report. Isolate that case and rerun its neighbours.
    if len(ids) == 1:
        return {ids[0]: ("crash", "crash", reason)}
    mid = len(ids) // 2
    return {
        **batch(ids[:mid], env, argument, springcraft, out),
        **batch(ids[mid:], env, argument, springcraft, out),
    }


def write(out, items, results):
    tmp = out / "outcomes.tmp"
    with tmp.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for key in sorted(results):
            w.writerow([key, items[key]["category"], *results[key]])
    tmp.replace(out / "outcomes.csv")


def resume(out, items, meta):
    saved = out / "run.json"
    results = {
        k: ("excluded", "", r["excluded"]) for k, r in items.items() if r["excluded"]
    }
    if saved.exists():
        if json.loads(saved.read_text()) != meta:
            raise ValueError(
                "different run configuration or suite contents, choose a fresh output directory"
            )
        if (out / "outcomes.csv").exists():
            with (out / "outcomes.csv").open(newline="") as f:
                seen = set()
                for row in csv.DictReader(f):
                    key = row["id"]
                    value = tuple(row[k] for k in FIELDS[2:])
                    if (
                        key in seen
                        or row["category"] != items[key]["category"]
                        or value[0] not in OUTCOMES
                        or (key in results or value[0] == "excluded")
                        and results.get(key) != value
                    ):
                        raise ValueError("invalid checkpoint")
                    seen.add(key)
                    results[key] = value
    elif (out / "outcomes.csv").exists():
        raise ValueError("unidentified checkpoint")
    else:
        save(saved, meta)
    return results


def run(suite, driver, out, jobs=4, timeout=60, compiler_version=None, mode="replay"):
    suite, out = suite.resolve(), out.resolve()
    items = inventory(suite)
    command = shlex.split(driver) if mode == "replay" else [str(Path(driver).resolve())]
    if (
        not ADAPTER.is_file()
        or not command
        or not shutil.which(command[0])
        or jobs < 1
        or timeout <= 0
    ):
        raise ValueError(
            "build the observed adapter and specify a driver, positive jobs and timeout"
        )
    if (
        os.getenv("PARTDOWN_FAMILY_PILOT")
        or os.getenv("PARTDOWN_SECTIONS_TRIAL")
        or os.getenv("PARTDOWN_HEALING_TRIAL")
        or os.getenv("PARTDOWN_CONTACTS_TRIAL")
        or os.getenv("PARTDOWN_COVERAGE_TRIAL")
        or os.getenv("PARTDOWN_OCCT_POINTS") == "1"
        or os.getenv("PARTUP_POINT_EDGES") == "1"
    ):
        raise ValueError("use native defaults")
    out.mkdir(parents=True, exist_ok=True)
    meta = metadata(suite, command, compiler_version, timeout, mode)
    results = resume(out, items, meta)
    if mode == "record":
        for key, r in items.items():
            if r["excluded"]:
                folder = suite / "cases" / key
                folder.mkdir(parents=True, exist_ok=True)
                save(folder / "index.json", {"case": key, "steps": []})
    pending = sorted(items.keys() - results.keys())
    env = dict(
        os.environ,
        PARTDOWN_CWD=os.getcwd(),
        PARTDOWN_SUITE_MODE=mode,
        PARTDOWN_CASES=str(suite / "cases"),
        PARTDOWN_TIMEOUT=str(timeout),
    )
    argument = json.dumps(command) if mode == "replay" else command[0]
    # Interleave categories to spread expensive cases across independent processes.
    count = (len(pending) + 199) // 200
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [
            pool.submit(
                batch, pending[n::count], env, argument, meta["springcraft"], out
            )
            for n in range(count)
        ]
        for task in as_completed(tasks):
            results.update(task.result())
            write(out, items, results)
            print(len(results), "of", len(items), flush=True)
    if results.keys() != items.keys():
        raise ValueError("incomplete run")
    write(out, items, results)
    print(dict(Counter(v[0] for v in results.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--driver", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--compiler-version")
    run(**vars(parser.parse_args()))
