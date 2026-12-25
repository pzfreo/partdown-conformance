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


def check(folder, ids, chains):
    reports = []
    for name in ("live.csv","outcomes.csv"):
        data = rows(folder/name)
        assert len(data)==len(ids) and {r["id"] for r in data}==ids.keys()
        reports.append({r["id"]:(r["outcome"],r["result"]) for r in data})
    assert reports[0]==reports[1]
    for i in ids:
        case = folder/"cases"/i
        entries = list(lookup(case).values())
        if chains:
            assert entries[0]["op"]=="extrude"
            if reports[0][i]==PASS:
                assert [r["op"] for r in entries]==["extrude","fillet"]
                before,after = [(case/r["file"]).read_text() for r in entries]
                assert after.startswith(before[:-2]+"  corners = fillet(edges(near: ")
            continue
        if len(entries)==2:
            stock,edit = entries
            assert stock["op"]=="read" and edit["op"] in ("fillet","chamfer")
            if reports[0][i]==PASS:
                assert (case/edit["file"]).read_text().startswith(
                    (case/stock["file"]).read_text()[:-2]+"  rim = "+edit["op"]+"(")
        entry = entries[0]
        assert len(entries) in (1,2)
        assert entry["op"]=="read"
        if reports[0][i]==PASS:
            assert (case/entry["file"]).read_text().startswith("partdown 2\n")
    print(folder.name,Counter((ids[i],v) for i,v in reports[0].items()))
    return Counter(ids[i] for i,v in reports[0].items() if v==PASS)


def run(out, phase, series):
    chains = series=="chains"
    items = inventory(ROOT/"suite")
    selected = rows(HERE/series/"selection.csv")
    assert len(selected)==len({r["id"] for r in selected})=={"chains":20,"surfaces":10,"":110,"components":9,"recovery":9,"markings":9,"strips":9,"analytic_nist":9}[series]
    assert all(items[r["id"]]["excluded"]=="STEP fixture" for r in selected)
    pilot = {r["id"]:r["family"] for r in selected if r["phase"]=="pilot"}
    groups = {"chains":["Four","Five or six","Seven or eight"],
              "analytic_nist":["CTC04","CTC05","AP242 analytic"],
              "strips":["Spline joins","Blended slots","FTC08"],
              "markings":["Engravings","Intersecting axes","Repeated blends"],
              "recovery":["Incomplete inputs","Parallel bores","Crossed bores"],
              "components":["Analytic fixtures","ap203","ap242"],
              "surfaces":["Implicit knots","Explicit knots","Spherical"],
              "":["Mesh","Planar","Turned"]}
    assert Counter(pilot.values())==dict.fromkeys(groups[series],3)
    if phase=="pilot":
        ids = pilot
    else:
        wins = check(out/"pilot",pilot,chains)
        ids = {r["id"]:r["family"] for r in selected if r["phase"]=="expand" and wins[r["family"]]==3}
        if series in ("components","recovery","markings","strips","analytic_nist"):
            assert not ids and phase=="audit"
            return wins
        if phase=="audit":
            return check(out/"expand",ids,chains)
    folder = out/phase
    folder.mkdir(parents=True)
    for mode in ("record","replay"):
        env = dict(os.environ,PARTDOWN_EXCHANGE="roundtrip" if chains else "read",PARTDOWN_SUITE_MODE=mode,
                   PARTDOWN_TIMEOUT="60",PARTDOWN_CASES=str(folder/"cases"))
        arg = os.environ["PARTUP"] if mode=="record" else json.dumps([str(ADAPTER.with_name("partup-driver"))])
        write(folder,items,batch(sorted(ids),env,arg,"3.1.1",folder))
        if mode=="record":
            (folder/"outcomes.csv").rename(folder/"live.csv")
    check(folder,ids,chains)


if __name__=="__main__":
    if not __debug__ or len(sys.argv) not in (3,4) or sys.argv[2] not in ("pilot","expand","audit"):
        raise SystemExit("usage: check.py output-folder pilot|expand|audit [chains|surfaces|components|recovery|markings|strips|analytic_nist]")
    assert sys.argv[3:] in ([],["chains"],["surfaces"],["components"],["recovery"],["markings"],["strips"],["analytic_nist"])
    run(Path(sys.argv[1]).resolve(),sys.argv[2],sys.argv[3] if len(sys.argv)==4 else "")
