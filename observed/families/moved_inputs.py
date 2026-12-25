"""Supplement only missing moved sweep inputs in a new, unscored copy."""
import argparse
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]/"suite")]
from families.recheck import render
from protocol import digest, operation, save
from replay import lookup


def complete(original, destination, data):
    case = data["id"]
    assert case.startswith("sweeps-twisted-") and Path(case).name == case
    folder = destination/"cases"/case
    shutil.copytree(original/"cases"/case, folder)
    index = json.loads((folder/"index.json").read_text())
    recorded = lookup(folder)
    a,b = data["a"],data["b"]
    assert digest(a) in recorded and a["kind"]=="sweep_path" and b["kind"]=="box"
    extra = []
    for request in (a,b,dict(op="intersection",a=a,b=b)):
        key,op = digest(request),operation(request)
        text = render(request)
        if key in recorded:
            assert (folder/recorded[key]["file"]).read_text()==text
            continue
        name = f"moved-{op}.part"
        with (folder/name).open("x") as stream:
            stream.write(text)
        step = dict(request=key,op=op,file=name)
        index["steps"].append(step)
        extra.append(step)
    save(folder/"index.json",index)
    table = lookup(folder)
    assert all(table[digest(r)]["op"]==operation(r) for r in (a,b,dict(op="intersection",a=a,b=b)))
    return extra


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    parser.add_argument("--original",type=Path,default=HERE/"coverage/round89")
    args = parser.parse_args()
    args.destination.mkdir()
    extras = {}
    for line in sys.stdin:
        row = json.loads(line)
        extras[row["id"]] = complete(args.original,args.destination,row)
    assert len(extras)==2
    save(args.destination/"supplements.json",extras)
