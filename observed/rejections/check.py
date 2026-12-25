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
        entries = list(lookup(case).values())
        if len(entries)==4:
            assert [e["op"] for e in entries]==["sphere","box","difference","fillet"]
            assert all((case/e["file"]).read_text().startswith("partdown 2\n") for e in entries)
            entries=entries[2:]
        assert len(entries) in (1,2)
        for entry in entries:
            assert "file" in entry and entry["op"] in (
                "extrude", "cylinder", "box", "difference", "torus", "sweep", "through", "draft", "screw", "chamfer_two", "chamfer_distances", "move_faces","offset_faces","revolve","sphere","cone","fillet","shell","chamfer")
            assert (case/entry["file"]).read_text().startswith("partdown 2\n")
        if len(entries)==2:
            stock,edit = entries
            assert stock["op"] in ("box","extrude","cylinder","difference")
            if edit["op"] in ("chamfer_two","chamfer_distances"):
                after=(case/edit["file"]).read_text()
                assert stock["op"]=="box"
                if edit["op"]=="chamfer_two":
                    assert "strip = rect(" in after and after.count(" = extrude(")==3
                else:
                    assert after.startswith((case/stock["file"]).read_text()[:-2])
                    assert after.count(" = chamfer(edges(near: ")==3
                continue
            if edit["op"]=="draft":
                after=(case/edit["file"]).read_text()
                assert stock["op"]=="box" and "draft:" in after and "outside:true" in after
                continue
            if edit["op"] in ("move_faces","offset_faces"):
                after = (case/edit["file"]).read_text()
                assert " - " in after and "extrude(" in after
                assert after!=(case/stock["file"]).read_text()
                continue
            assert (case/edit["file"]).read_text().startswith(
                (case/stock["file"]).read_text()[:-2]+"  edit = "+edit["op"]+"(")
    return results[0]


EXPANSION = {".":[2,2,2],"meridians":[1,1,2],"limits":[3,4,10],"selectors":[2,3,6],"fillets":[5,13],"profiles":[2,2],"displacement":[2,2,5],"rolling":[1,1],"folds":[1],"planes":[5,5],"contacts":[1,2,2],"joints":[1,1],"winding":[]}


def main(out, audit, series):
    selection = rows(HERE/series/"selection.csv")
    assert len(selection) == len({r["id"] for r in selection}) == 9+sum(EXPANSION[series])
    items = inventory(ROOT/"suite")
    assert all(items[r["id"]]["excluded"]=="unverified rejection policy" for r in selection)
    for phase in ("pilot", "expand"):
        group = {r["id"]: r["family"] for r in selection if r["phase"] == phase}
        assert sorted(Counter(group.values()).values()) == ([3]*3 if phase=="pilot" else EXPANSION[series])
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
                if series=="winding":
                    env["PARTDOWN_B18_WINDING"]="1"
                if series=="contacts":
                    env["PARTDOWN_SECTIONS_TRIAL"]="1"
                    env["PARTDOWN_COVERAGE_TRIAL"]="round4"
                if series=="planes":
                    env["PARTDOWN_SECTIONS_TRIAL"]="1"
                if series=="folds":
                    env["PARTDOWN_HEALING_TRIAL"]="1"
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
    if not __debug__ or len(sys.argv) not in (3,4) or sys.argv[2] not in ("run","audit"):
        raise SystemExit("usage: check.py output-folder run|audit [meridians|limits|selectors|fillets|profiles|displacement|rolling|folds|planes|contacts|joints|winding]")
    series = sys.argv[3] if len(sys.argv)==4 else "."
    assert series in EXPANSION
    main(Path(sys.argv[1]).resolve(), sys.argv[2]=="audit",series)
