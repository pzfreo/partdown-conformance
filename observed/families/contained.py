"""Replay a bounded sweep alternative to rounds 79 and 89 with curved B36 controls."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys

from rims import HERE, ROOT, plan, trial, inventory, write
sys.path.insert(0,str(HERE.parent))
from families.placed_twist import check
from replay import lookup

SWEEPS = {
    "sweeps-twisted-8220128796324bd5":4,
    "sweeps-twisted-47df243637edde1f":4,
    "sweeps-twisted-e08ee35339a1d05b":16,
    "sweeps-twisted-15ca7d7c987644df":64,
    "sweeps-twisted-45d01cd83ce270d5":128,
    "sweeps-twisted-b9dd1be5123dbfad":128,
}
EXTRA = {"sweeps-twisted-f6b672962792792d":16,"sweeps-twisted-a158abdd2ac83a75":64}


def group(n):
    return "Dense" if n>=64 else "Moderate"


def samples():
    ids={i:g for i,g in plan("round89")[0].items() if i.startswith("fixture-sew-")}
    ids.update({i:group(n) for i,n in SWEEPS.items()})
    assert sorted(Counter(ids.values()).values())==[3,3,3]
    return ids


def verify(folder,i,n,partial=False):
    table=lookup(folder)
    assert {r["file"] for r in table.values()}=={p.name for p in folder.glob("*.part")}
    assert len(table)==(8 if partial else 10)
    files=[]
    for j,op in enumerate(("sweep_path","box","union","intersection","intersection",
                           "difference","difference","sweep_path","box","intersection"),1):
        if j>len(table):
            break
        name=f"{j:02}-{op}.part"
        entry, = [r for r in table.values() if r["file"]==name]
        assert entry["op"]==op
        text=(folder/name).read_text()
        check(text,True)
        if j in (1,4,5,6,7,8,10):
            turns = re.findall(r"helix\(pitch:([^,]+),turns:(\d+),about:spindle\)",text)
            assert sum(int(t) for _,t in turns)==n
            assert all(float(p)==10/n for p,_ in turns)
            assert text.count("circle(r:0.5,center:[1.5,0])")==len(turns)
        files.append(text)
    a,b,union,ab,ba,_,_,moved=files[:8]
    assert a==ab==ba and b==union
    if not partial:
        assert moved==files[9]
    assert json.loads((folder/"index.json").read_text())["case"]==i


def audit(root):
    from check_sewing import results
    pilot=samples()
    for phase,ids in (("pilot",pilot),("expand",{i:group(n) for i,n in EXTRA.items() if n==16})):
        folder=root/phase
        live=results(folder/"live.csv")
        assert live==results(folder/"outcomes.csv") and live.keys()==ids.keys()
        assert {p.name for p in (folder/"cases").iterdir()}==ids.keys()
        for i in ids:
            case=folder/"cases"/i
            n=(SWEEPS | EXTRA).get(i)
            assert live[i]==(("timeout","timeout") if n==128 else ("pass","1e-7"))
            if n:
                verify(case,i,n,n==128)
            else:
                old=HERE/"coverage/round89/cases"/i
                def content(path):
                    return {p.name:p.read_bytes() for p in path.iterdir()}
                assert content(case)==content(old)


def run(root,phase):
    if phase=="audit":
        return audit(root)
    from check_sewing import results
    ids=samples()
    if phase=="expand":
        live=results(root/"pilot/live.csv")
        replay=results(root/"pilot/outcomes.csv")
        assert live.keys()==replay.keys()==ids.keys()
        ids={i:group(n) for i,n in EXTRA.items()
             if all(live[k]==replay[k]==("pass","1e-7") for k in ids if ids[k]==group(n))}
        if not ids:
            return
    folder=root/phase
    folder.mkdir(parents=True)
    os.environ["PARTDOWN_CONTAINED_TWIST"]="1"
    items=inventory(ROOT/"suite")
    for mode in ("record","replay"):
        rows=trial(folder,ids,mode,"round89")
        write(folder,items,rows)
        if mode=="record":
            (folder/"outcomes.csv").rename(folder/"live.csv")
    assert results(folder/"live.csv")==results(folder/"outcomes.csv")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=3 or sys.argv[2] not in ("pilot","expand","audit"):
        raise SystemExit("usage: contained.py output-directory pilot|expand|audit")
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
