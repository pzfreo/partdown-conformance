"""Run the STEP translation supplement separately from direct Partdown cases."""
from collections import Counter
import csv
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/"suite"))
from run import ADAPTER, inventory, batch, write
from replay import lookup

PASS = ("pass","1e-7")


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def check(folder, ids):
    reports = []
    for name in ("live.csv","outcomes.csv"):
        data = rows(folder/name)
        assert len(data)==len(ids) and {r["id"] for r in data}==ids.keys()
        reports.append({r["id"]:(r["outcome"],r["result"]) for r in data})
    assert reports[0]==reports[1]
    for i in ids:
        case = folder/"cases"/i
        entry, = lookup(case).values()
        assert entry["op"]=="read"
        if reports[0][i]==PASS:
            assert (case/entry["file"]).read_text().startswith("partdown 2\n")
    print(folder.name,Counter((ids[i],v) for i,v in reports[0].items()))
    return Counter(ids[i] for i,v in reports[0].items() if v==PASS)


def run(out, phase):
    items = inventory(ROOT/"suite")
    selected = rows(HERE/"selection.csv")
    assert len(selected)==len({r["id"] for r in selected})==110
    assert all(items[r["id"]]["excluded"]=="STEP fixture" for r in selected)
    pilot = {r["id"]:r["family"] for r in selected if r["phase"]=="pilot"}
    assert Counter(pilot.values())==dict.fromkeys(["Mesh","Planar","Turned"],3)
    if phase=="pilot":
        ids = pilot
    else:
        wins = check(out/"pilot",pilot)
        ids = {r["id"]:r["family"] for r in selected if r["phase"]=="expand" and wins[r["family"]]==3}
        if phase=="audit":
            return check(out/"expand",ids)
    folder = out/phase
    folder.mkdir(parents=True)
    for mode in ("record","replay"):
        env = dict(os.environ,PARTDOWN_EXCHANGE="read",PARTDOWN_SUITE_MODE=mode,
                   PARTDOWN_TIMEOUT="60",PARTDOWN_CASES=str(folder/"cases"))
        arg = os.environ["PARTUP"] if mode=="record" else json.dumps([str(ADAPTER.with_name("partup-driver"))])
        write(folder,items,batch(sorted(ids),env,arg,"3.1.1",folder))
        if mode=="record":
            (folder/"outcomes.csv").rename(folder/"live.csv")
    check(folder,ids)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=3 or sys.argv[2] not in ("pilot","expand","audit"):
        raise SystemExit("usage: check.py output-folder pilot|expand|audit")
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
