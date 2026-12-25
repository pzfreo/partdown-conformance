"""Compile actual files. A STEP read is an integrity check, never the original verdict."""

import argparse
import csv
import hashlib
import json
import math
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def check(inputs, compiler, verifier, output, jobs, build_only=False, timeout=60):
    rows = json.loads((inputs / "index.json").read_text())
    for r in rows:
        for name, digest in r.get("dependency", {}).items():
            if hashlib.sha256((inputs / name).read_bytes()).hexdigest() != digest:
                raise ValueError(name)
    files = [
        (r["id"], name, digest) for r in rows for name, digest in r["files"].items()
    ]

    def one(item):
        key, name, digest = item
        path = inputs / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with tempfile.TemporaryDirectory() as tmp:
            step = Path(tmp, "solid.step")
            stage = "build"
            try:
                subprocess.run(
                    [compiler, "build", path, "-o", step],
                    check=True,
                    capture_output=True,
                    timeout=timeout,
                )
                if not step.is_file() or step.stat().st_size == 0:
                    return [key, name, stage, "missing STEP"]
                if build_only:
                    return [key, name, "built", ""]
                stage = "read"
                r = subprocess.run(
                    [verifier, step], check=True, capture_output=True, timeout=30
                )
                values = list(map(float, r.stdout.split()))
                if len(values) != 2 or not all(
                    math.isfinite(x) and x > 0 for x in values
                ):
                    raise ValueError(name)
            except subprocess.CalledProcessError as e:
                message = e.stderr.decode(errors="replace").replace(str(path), name)
                if e.returncode != 1 or stage == "build" and step.exists():
                    stage = "error"
                return [key, name, stage, " ".join(message.split())[:240]]
            except subprocess.TimeoutExpired:
                return [key, name, stage, "timeout"]
        return [key, name, "readable", ""]

    with ThreadPoolExecutor(jobs) as pool, output.open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "program", "status", "diagnostic"])
        counts = Counter()
        for row in pool.map(one, files):
            w.writerow(row)
            f.flush()
            counts[row[2]] += 1
        print(counts)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--compiler", default="partup")
    p.add_argument("--verifier", default="partdown-measure")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--build-only", action="store_true")
    p.add_argument("--timeout", type=int, default=60)
    check(**vars(p.parse_args()))
