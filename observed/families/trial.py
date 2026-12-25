"""Run only the frozen representatives. Keep excluded tests out of the score."""

import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def run(folder, cli, adapter, baseline):
    if not __debug__ or any(
        os.getenv(key) == "1" for key in ("PARTDOWN_OCCT_POINTS", "PARTUP_POINT_EDGES")
    ):
        raise ValueError("use the native compiler with validation enabled")
    with (HERE / "inventory.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["sample"]]
    if len(set(r["id"] for r in rows)) != 114 or Counter(
        r["family"] for r in rows
    ) != dict.fromkeys((r["family"] for r in rows), 3):
        raise ValueError("sample changed")
    folder = folder.resolve()
    folder.mkdir()
    inputs = folder / "inputs"
    inputs.mkdir()
    results = {}
    for group in ("models", "exchange", "rejections"):
        ids = [
            r["id"]
            for r in rows
            if (
                "models"
                if r["baseline"] == "unsupported"
                else "exchange"
                if r["category"] == "step"
                else "rejections"
            )
            == group
        ]
        selection = folder / (group + ".ids")
        selection.write_text("".join(i + "\n" for i in ids))
        report = folder / (group + ".json")
        result = subprocess.run(
            [adapter.resolve(), cli.resolve(), selection, "4", report],
            cwd=ROOT,
            env=dict(
                os.environ,
                PARTDOWN_OBSERVED_SOURCES=str(inputs),
                PARTDOWN_FAMILY_PILOT="0" if baseline else "1",
            ),
            capture_output=True,
            text=True,
        )
        if group == "rejections":
            if (
                result.returncode == 0
                or result.stderr.strip() != 'Error: "no observed rejection contract"'
            ):
                raise RuntimeError(result.stderr)
            for i in ids:
                results[i] = ("blocked", "no observed rejection contract")
            (folder / "rejections.log").write_text(result.stderr)
            continue
        if result.returncode:
            raise RuntimeError(result.stderr)
        raw = json.loads(report.read_text())
        if (
            raw["tolerance"] != 1e-7
            or raw["suite"] != "3.1.1"
            or raw["kernel"]["name"] != "partdown-observed"
        ):
            raise ValueError("wrong judge or adapter")
        if sorted(x["id"] for x in raw["cases"]) != sorted(ids):
            raise ValueError("incomplete report")
        for case in raw["cases"]:
            results[case["id"]] = (
                case["outcome"],
                case.get("why")
                or "unavailable operation for " + case["kind"] + "/" + case["test"]
                if case["outcome"] == "unsupported"
                else case.get("why", ""),
            )
    with (folder / "results.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["family", "sample", "id", "baseline", "trial", "detail"])
        for r in rows:
            w.writerow(
                [r["family"], r["sample"], r["id"], r["baseline"], *results[r["id"]]]
            )
    print(Counter(v[0] for v in results.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--cli", type=Path, default=ROOT.parent / "partup/target/release/partup"
    )
    parser.add_argument(
        "--adapter",
        type=Path,
        default=ROOT / "original/target/release/partdown-original",
    )
    parser.add_argument("--baseline", action="store_true")
    run(**vars(parser.parse_args()))
