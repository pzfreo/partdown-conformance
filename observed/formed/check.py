"""Check or re-record formed alternatives for already credited B18 plate refusals."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/"suite"))
from run import ADAPTER, batch, inventory, write


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def plan():
    groups = {"pilot":{},"expand":{}}
    for row in read(HERE/"selection.csv"):
        groups[row["phase"]][row["id"]] = row["core"]
    assert Counter(groups["pilot"].values())=={"Point":3,"Segment":3,"Polygon":3}
    assert list(groups["expand"].values())==["Polygon"]
    assert groups["pilot"].keys().isdisjoint(groups["expand"])
    credited = {r["id"] for r in read(ROOT/"results/combined/outcomes.csv")
                if r["result"]=="refused-as-allowed" and r["id"].startswith("fillet-plate-all-edges-at-half-thickness-")}
    assert credited==groups["pilot"].keys()|groups["expand"].keys()
    return groups


def verify(folder,ids):
    outcomes = read(folder/"outcomes.csv")
    assert len(outcomes)==len(ids)
    assert {r["id"] for r in outcomes}==ids.keys()=={p.name for p in (folder/"cases").iterdir()}
    wins = Counter()
    for row in outcomes:
        i = row["id"]
        case = folder/"cases"/i
        record = json.loads((case/"index.json").read_text())
        assert record["case"]==i
        assert {s["file"] for s in record["steps"]}=={p.name for p in case.glob("*.part")}
        assert any(s["op"]=="fillet" for s in record["steps"])
        if row["outcome"]=="pass" and row["result"]=="1e-7":
            wins[ids[i]] += 1
    return wins


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",type=Path,help="new directory for a separate live and replay run")
    args = parser.parse_args()
    groups = plan()
    wins = Counter()
    for phase,ids in groups.items():
        if phase=="expand" and wins["Polygon"]!=3:
            break
        folder = ((args.record or HERE)/phase).resolve()
        if args.record:
            folder.mkdir(parents=True)
            env = dict(os.environ,PARTDOWN_COVERAGE_TRIAL="formed",PARTDOWN_TIMEOUT="60",
                       PARTDOWN_CASES=str(folder/"cases"))
            def run(mode,driver):
                return batch(sorted(ids),dict(env,PARTDOWN_SUITE_MODE=mode),driver,"3.1.1",folder)
            live = run("record",env["UPPART"])
            replay = run("replay",json.dumps([str(ADAPTER.with_name("uppart-driver"))]))
            assert live.keys()==replay.keys()==ids.keys()
            assert all(live[i][:2]==replay[i][:2] for i in ids)
            write(folder,inventory(ROOT/"suite"),replay)
        wins = verify(folder,ids)
        print(phase,len(ids),wins,flush=True)


if __name__=="__main__":
    main()
