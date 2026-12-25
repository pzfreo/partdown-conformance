"""Verify curved B36 inputs, their sources and optional split round 89 archives."""
import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent))
from families import curved_sew, imported, space_cutter
from rims import plan
from protocol import digest


def results(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows)==len({r["id"] for r in rows})
    return {r["id"]:(r["outcome"],r["result"]) for r in rows}


def main(folder):
    fixtures = {"fixture-sew-ball":"ball-as-one-face",
                "fixture-sew-cone":"cone-as-one-face-and-its-base",
                "fixture-sew-lens":"lens-prism-faces"}
    nine,_ = plan("round89")
    live = results(folder/"live.csv")
    replay = results(folder/"outcomes.csv")
    assert live.keys()==replay.keys()
    assert set(live)=={i for i in nine if i.startswith("fixture-sew-")} or live.keys()==nine.keys()
    for i in live:
        if live[i]!=replay[i]:
            print("Provisional disagreement",i,live[i],replay[i])
            assert "pass" not in (live[i][0],replay[i][0])
        if not i.startswith("fixture-sew-"):
            continue
        assert live[i]==replay[i]==("pass","1e-7")
        case = folder/"cases"/i
        record = json.loads((case/"index.json").read_text())
        s, = record["steps"]
        name = fixtures[i.rsplit("-",1)[0]]
        path = ROOT/"upstream/suite/fixtures/step"/(name+".stp")
        req = dict(op="read",text=path.read_text(),sew=0.002)
        assert record["case"]==i and s["request"]==digest(req)
        assert (case/s["file"]).read_text()==curved_sew.render(req)
    alt = folder/"spaces"
    assert results(alt/"live.csv")==results(alt/"outcomes.csv")=={
        i:("timeout","timeout") for i in nine if i.startswith("part-gear-helical-")}
    for i in results(alt/"outcomes.csv"):
        case = alt/"cases"/i
        record = json.loads((case/"index.json").read_text())
        assert record["case"]==i
        imported.audit(record,case,space_cutter.check)
        if i in live:
            same = json.loads((folder/"cases"/i/"index.json").read_text())
            assert same["steps"][0]["request"]==record["steps"][0]["request"]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path,nargs="?",default=HERE/"coverage/round89")
    main(parser.parse_args().folder)
