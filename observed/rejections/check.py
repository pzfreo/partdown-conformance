"""Record, independently replay and audit required refusals outside the geometry score."""
from collections import Counter
import csv
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/"suite"))
from run import ADAPTER, batch, inventory, write
from replay import lookup

PASS = ("pass", "refused-as-required")


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def verify(folder, ids):
    results = []
    for name in ("live.csv", "outcomes.csv"):
        table = rows(folder/name)
        assert len(table) == len(ids) and {r["id"] for r in table} == ids
        results.append({r["id"]: (r["outcome"], r["result"]) for r in table})
    assert results[0] == results[1]
    for i in ids:
        case = folder/"cases"/i
        entry, = lookup(case).values()
        assert "file" in entry and entry["op"] in ("extrude", "cylinder")
        assert (case/entry["file"]).read_text().startswith("partdown 2\n")
    return results[0]


def main(out, audit):
    selection = rows(HERE/"selection.csv")
    assert len(selection) == len({r["id"] for r in selection}) == 15
    items = inventory(ROOT/"suite")
    assert all(items[r["id"]]["excluded"]=="unverified rejection policy" for r in selection)
    for phase in ("pilot", "expand"):
        group = {r["id"]: r["family"] for r in selection if r["phase"] == phase}
        assert sorted(Counter(group.values()).values()) == [3 if phase=="pilot" else 2]*3
        if phase == "expand":
            group = {i:g for i,g in group.items() if qualified[g] == 3}
        if not group:
            continue
        folder = out/phase
        if not audit:
            folder.mkdir(parents=True)
            for mode in ("record", "replay"):
                env = dict(os.environ, PARTDOWN_B18="dimensions", PARTDOWN_SUITE_MODE=mode,
                           PARTDOWN_TIMEOUT="60", PARTDOWN_CASES=str(folder/"cases"))
                arg = os.environ["PARTUP"] if mode=="record" else json.dumps(
                    [str(ADAPTER.with_name("partup-driver"))])
                data = batch(sorted(group), env, arg, "3.1.1", folder)
                write(folder, items, data)
                if mode=="record":
                    (folder/"outcomes.csv").rename(folder/"live.csv")
        results = verify(folder, set(group))
        qualified = Counter(group[i] for i,v in results.items() if v==PASS)
        print(phase, Counter(results.values()), qualified, flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=3 or sys.argv[2] not in ("run","audit"):
        raise SystemExit("usage: check.py output-folder run|audit")
    main(Path(sys.argv[1]).resolve(), sys.argv[2]=="audit")
