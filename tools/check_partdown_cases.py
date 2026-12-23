"""Build translated intersections or score matching STEP files from another producer."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import subprocess


def check(entry, args):
    stem = entry["stem"]
    step = args.steps / (stem + ".step")
    stage = "build" if args.build else "read"
    try:
        if args.build:
            subprocess.run([args.compiler, "build", args.cases / (stem + ".part"), "-o", step],
                           check=True, capture_output=True, timeout=30)
        stage = "read"
        proc = subprocess.run([args.verifier, step], check=True,
                              capture_output=True, timeout=30)
        got = dict(zip(("volume", "area"), map(float, proc.stdout.split()), strict=True))
        failed = [k for k, value in got.items() if not math.isfinite(value) or
                  (entry[k] is not None and abs(value - entry[k]) > entry[k + "_limit"])]
        return dict(entry, actual=got, status="+".join(failed) or "pass")
    except subprocess.CalledProcessError as exc:
        return dict(entry, status=stage, error=exc.stderr.decode(errors="replace")[:500])
    except subprocess.TimeoutExpired:
        return dict(entry, status=stage, error="timeout")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path, help="generated directory with manifest.json")
    parser.add_argument("steps", type=Path, help="directory containing case-NNNN.step")
    parser.add_argument("--build", action="store_true", help="create a new STEP directory with UpPart")
    parser.add_argument("--compiler", default="uppart")
    parser.add_argument("--verifier", default="target/release/partdown-measure")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads((args.cases / "manifest.json").read_text())
    if not manifest["entries"]:
        parser.error("empty manifest")
    if args.build:
        args.steps.mkdir()
    results = [check(e, args) for e in manifest["entries"]]
    counts = Counter(r["status"] for r in results)
    print(dict(counts))
    report = dict(manifest, entries=results, counts=counts)
    args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return int(counts["pass"] != len(results))


if __name__ == "__main__":
    raise SystemExit(main())
