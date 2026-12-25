"""Compile Partdown or independently grade a producer's STEP directory."""

import argparse
import json
import math
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def evaluate(entry, verifier, step):
    probes = entry.get("points") or []
    box = entry.get("bbox")
    cmd = [verifier, step]
    if probes or box:
        cmd.append("--probe")
    data = "".join(" ".join(map(str, p)) + "\n" for p, _ in probes)
    proc = subprocess.run(
        cmd, input=data.encode(), check=True, capture_output=True, timeout=30
    )
    lines = proc.stdout.decode().splitlines()
    got = dict(zip(("volume", "area"), map(float, lines[0].split()), strict=True))
    if any(not math.isfinite(x) or x <= 0 for x in got.values()):
        raise ValueError("invalid mass")
    failed = [
        k
        for k, value in got.items()
        if entry[k] is not None and abs(value - entry[k]) > entry[k + "_limit"]
    ]
    if box:
        bounds = list(map(float, lines[1].split()))
        if any(
            not math.isfinite(a) or abs(a - b) > 1e-6
            for a, b in zip(bounds, box[0] + box[1], strict=True)
        ):
            failed.append("bounds")
        got["bounds"] = bounds
    if probes:
        mismatches = sum(
            actual != want for actual, (_, want) in zip(lines[2:], probes, strict=True)
        )
        got["point_errors"] = mismatches
        if mismatches:
            failed.append("points")
    if not probes and not box and entry["volume"] is None and entry["area"] is None:
        raise ValueError("no reference checks")
    return dict(entry, actual=got, status="+".join(failed) or "pass")


def check(entry, args):
    stem = entry["stem"]
    step = args.steps / (stem + ".step")
    reject = entry.get("reject", False)
    stage = "build" if args.build else "read"
    try:
        if args.build:
            subprocess.run(
                [args.compiler, "build", args.cases / (stem + ".part"), "-o", step],
                check=True,
                capture_output=True,
                timeout=30,
            )
        if reject:
            return dict(
                entry,
                status="accepted-invalid"
                if args.build or step.exists()
                else "unobserved",
            )
        stage = "read"
        return evaluate(entry, args.verifier, step)
    except subprocess.CalledProcessError as exc:
        error = exc.stderr.decode(errors="replace")[:500]
        if stage == "build" and exc.returncode == 1 and not step.exists():
            # These diagnostics are specific to the optional PartUp adapter.
            reason = error.partition(".part:")[2]
            if reject and reason.startswith(
                (
                    "expected positive length",
                    "expected positive sweep depth",
                    "kernel: invalid input:",
                    "invalid number of vertices or corner radii",
                    "unsupported: the region crosses itself",
                )
            ):
                stage = "pass"
            elif reason.startswith(
                ("unsupported:", "placed sketches require finite linear motion")
            ):
                stage = "unsupported"
        return dict(entry, status=stage, error=error, exit_code=exc.returncode)
    except subprocess.TimeoutExpired:
        return dict(entry, status=stage + "-timeout")
    except (ValueError, IndexError) as exc:
        return dict(entry, status="measurement-error", error=str(exc))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "cases", type=Path, help="generated directory with manifest.json"
    )
    parser.add_argument(
        "steps", type=Path, help="STEP directory using matching filename stems"
    )
    parser.add_argument(
        "--build", action="store_true", help="create a new STEP directory with PartUp"
    )
    parser.add_argument("--compiler", default="partup")
    parser.add_argument("--verifier", default="target/release/partdown-measure")
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    manifest = json.loads((args.cases / "manifest.json").read_text())
    entries = manifest["entries"]
    if not entries or args.jobs < 1:
        parser.error("need a nonempty manifest and positive job count")
    stems = [r["stem"] for r in entries]
    if len(set(stems)) != len(stems) or any(Path(s).name != s or not s for s in stems):
        parser.error("invalid or duplicate stem")
    if args.build:
        args.steps.mkdir()
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda entry: check(entry, args), entries))
    counts = Counter(r["status"] for r in results)
    print(dict(counts))
    per_id = {}
    for r in results:
        per_id.setdefault(r["id"], []).append(r["status"])
    passed = sum(all(status == "pass" for status in group) for group in per_id.values())
    print(f"{passed} of {len(per_id)} source IDs passed every translated check")
    report = dict(
        manifest,
        entries=results,
        counts=counts,
        represented_ids=len(per_id),
        passing_ids=passed,
    )
    args.report.write_text(json.dumps(report, allow_nan=False) + "\n")
    return int(counts["pass"] != len(results))


if __name__ == "__main__":
    raise SystemExit(main())
