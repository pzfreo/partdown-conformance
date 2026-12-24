"""Record the next frozen pilot samples and replay without translation."""

from collections import Counter
import argparse
import csv
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "suite"))
from run import ADAPTER, batch, inventory, write  # noqa: E402


def plan(pilot="rims"):
    with (HERE / "inventory.csv").open() as f:
        rows = list(csv.DictReader(f))
    sizes = Counter(r["family"] for r in rows if r["baseline"] == "unsupported")
    if pilot == "sections":
        groups = dict(sizes.most_common(9)[6:])
    else:
        groups = dict(sizes.most_common(6)[3:])
        groups["STEP solid import"] = sum(
            r["family"] == "STEP solid import" for r in rows
        )
    sample = {
        r["id"]: r["family"] for r in rows if r["family"] in groups and r["sample"]
    }
    if Counter(sample.values()) != dict.fromkeys(groups, 3):
        raise ValueError("need three frozen samples per group")
    return sample, {
        r["id"]: r["family"]
        for r in rows
        if r["family"] in groups and not r["sample"] and r["baseline"] == "unsupported"
    }


def trial(folder, ids, mode, pilot):
    compiler = Path(
        os.environ.get("UPPART", ROOT.parent / "uppart/target/release/uppart")
    ).resolve()
    env = dict(
        os.environ,
        PARTDOWN_SUITE_MODE=mode,
        PARTDOWN_CASES=str(folder / "cases"),
        PARTDOWN_TIMEOUT="60",
        UPPART=str(compiler),
    )
    if pilot == "sections":
        env["PARTDOWN_SECTIONS_TRIAL"] = "1"
    elif mode == "record":
        env["PARTDOWN_FAMILY_PILOT"] = "rims"
    arg = (
        str(compiler)
        if mode == "record"
        else json.dumps([str(ADAPTER.with_name("uppart-driver"))])
    )
    result = batch(sorted(ids), env, arg, "3.1.1", folder)
    print(mode, Counter((ids[k], v[1]) for k, v in result.items()), flush=True)
    return result


def run(folder, replay_only=False, pilot="rims"):
    if not __debug__ or any(
        os.getenv(k)
        for k in (
            "PARTDOWN_OCCT_POINTS",
            "UPPART_POINT_EDGES",
            "PARTDOWN_FAMILY_PILOT",
            "PARTDOWN_SECTIONS_TRIAL",
        )
    ):
        raise ValueError("need native defaults")
    folder = folder.resolve()
    if not replay_only:
        folder.mkdir()
    ids, rest = plan(pilot)
    items = inventory(ROOT / "suite")
    if replay_only:
        with (folder / "outcomes.csv").open(newline="") as src:
            rows = {
                r["id"]: (r["outcome"], r["result"], r["reason"])
                for r in csv.DictReader(src)
            }
    else:
        rows = trial(folder, ids, "record", pilot)
    wins = Counter(
        ids[k] for k, v in rows.items() if k in ids and v[:2] == ("pass", "1e-7")
    )
    extra = {i: g for i, g in rest.items() if wins[g] == 3}
    if extra and not replay_only:
        rows.update(trial(folder, extra, "record", pilot))
    if (
        rows.keys() != set(ids) | set(extra)
        or {p.name for p in (folder / "cases").iterdir()} != rows.keys()
    ):
        raise ValueError("wrong pilot selection")
    if not replay_only:
        write(folder, items, rows)
    replay = trial(folder, ids | extra, "replay", pilot)
    if {k: v[:2] for k, v in rows.items()} != {k: v[:2] for k, v in replay.items()}:
        raise ValueError("replay differs")
    if not replay_only:
        write(folder, items, replay)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pilot", choices=["rims", "sections"], default="rims")
    parser.add_argument("--replay-only", action="store_true")
    run(**vars(parser.parse_args()))
