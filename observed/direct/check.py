"""Audit archived direct variants offline or replay a named phase with any driver."""
from collections import Counter
import argparse
import json
import os
from pathlib import Path
import shlex

from exercise import HERE, ROOT, audit, batch, inventory, read, write


def archive(name, phase):
    rows = read(HERE/(name+".csv"))
    assert len({r["id"] for r in rows})==len(rows)
    pilots = [r for r in rows if r["phase"]=="pilot"]
    assert sorted(Counter(r["family"] for r in pilots).values())==[3,3,3]
    assert all(r["phase"] in ("pilot","expand") for r in rows)
    if phase=="pilot":
        chosen = pilots
    else:
        _,_,wins = archive(name,"pilot")
        chosen = [r for r in rows if r["phase"]=="expand" and wins[r["family"]]==3]
    folder = HERE/name/phase
    if not chosen:
        assert not folder.exists()
        return folder,{},Counter()
    results = read(folder/"outcomes.csv")
    verdict = {r["id"]:(r["outcome"],r["result"]) for r in results}
    assert len(verdict)==len(results)
    audit(folder,chosen,verdict)
    wins = Counter(r["family"] for r in chosen if verdict[r["id"]]==("pass","1e-7"))
    return folder,verdict,wins


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    names = [p.stem for p in HERE.glob("*.csv") if p.stem!="coverage"]
    names.extend("v022/"+p.stem for p in (HERE/"v022").glob("*.csv") if p.stem!="coverage")
    names.extend("special/"+p.stem for p in (HERE/"special").glob("*.csv") if p.stem!="coverage")
    names.extend("followup/"+p.stem for p in (HERE/"followup").glob("*.csv"))
    parser.add_argument("name",choices=sorted(names))
    parser.add_argument("phase",choices=("pilot","expand"))
    parser.add_argument("--driver",help="command accepting a Partdown input and a STEP destination")
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    if bool(args.driver)!=bool(args.out):
        parser.error("use --driver and --out together")
    folder,verdict,wins = archive(args.name,args.phase)
    print(len(verdict),"archived cases,",sum(wins.values()),"strict passes")
    if not args.driver or not verdict:
        return
    out = args.out.resolve()
    out.mkdir(parents=True)
    env = dict(os.environ,PARTDOWN_SUITE_MODE="replay",PARTDOWN_CASES=str(folder/"cases"),
               PARTDOWN_TIMEOUT="60",PARTDOWN_COVERAGE_TRIAL="direct",
               PARTDOWN_DIRECT_BATCH=Path(args.name).name,PARTDOWN_CWD=os.getcwd())
    for key in ("PARTDOWN_OCCT_POINTS","UPPART_POINT_EDGES","PARTDOWN_FAMILY_PILOT",
                "PARTDOWN_SECTIONS_TRIAL","PARTDOWN_HEALING_TRIAL","PARTDOWN_CONTACTS_TRIAL"):
        env.pop(key,None)
    results = batch(sorted(verdict),env,json.dumps(shlex.split(args.driver)),"3.1.1",out)
    write(out,inventory(ROOT/"suite"),results)
    print(Counter(v[:2] for v in results.values()))


if __name__=="__main__":
    main()
