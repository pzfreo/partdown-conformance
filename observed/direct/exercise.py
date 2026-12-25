"""Record and independently replay operation-specific variants of Springcraft IDs."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from hashlib import sha256
import os
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/"suite"))
from run import ADAPTER, batch, inventory, write  # noqa: E402


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def audit(folder, rows, results):
    assert set(results)=={r["id"] for r in rows}=={p.name for p in (folder/"cases").iterdir()}
    for r in rows:
        root = folder/"cases"/r["id"]
        index = json.loads((root/"index.json").read_text())
        assert index["case"]==r["id"]
        command = r["command"]
        seen = set()
        edits = set()
        chain = []
        for step in index["steps"]:
            if "file" not in step:
                assert "unsupported" in step and results[r["id"]][0]!="pass"
                continue
            seen.add(step["file"])
            text = (root/step["file"]).read_text()
            assert text.startswith("partdown 2\n")
            if "tool" in step and r.get("request")=="fillet_radii":
                tools = [step["tool"],*step.get("additional_tools",[])]
                assert len(tools) in (2,4) and len(set(tools))==len(tools)
                for j,name in enumerate(tools):
                    tool = (root/name).read_text()
                    assert name=="tool-"+sha256(tool.encode()).hexdigest()+".part"
                    assert f'use side{j} = part("{name}")' in text
                    assert f"cut(import: side{j}," in text
                    assert tool.startswith("partdown 2\n") and tool.count(" = fillet(")==1
                    text += tool
                    seen.add(name)
            elif "tool" in step:
                tool = (root/step["tool"]).read_text()
                assert step["tool"]=="tool-"+sha256(tool.encode()).hexdigest()+".part"
                assert f'part("{step["tool"]}")' in text and "cut(import: wedge," in text
                assert tool.startswith("partdown 2\n")
                text += tool
                seen.add(step["tool"])
            operation = step["op"]
            if r.get("request")==operation:
                assert operation in ("fillet_faces","fillet_radii","fillet_variable","fillet_setback",
                                     "offset_faces","chamfer_two","chamfer_distances")
                assert command==operation.split("_")[0]
                operation = command
            if operation in command.split("+"):
                edits.add(operation)
                if operation=="draft":
                    assert re.search(r"= extrude\(plan\d+,[-.0-9]+,draft:[.0-9]+ deg\)",text)
                else:
                    names = re.findall(r"^ +(\w+) = (?:fillet|chamfer)\(",text,re.M)
                    if "additional_tools" in step:
                        assert operation=="fillet" and names==["rim"]*len(tools)
                    else:
                        assert len(names)==len(set(names)), (r["id"],step["file"],names)
                    calls = re.findall(r"^ +\w+ = (fillet|chamfer|shell|offset)\(",text,re.M)
                    assert operation in calls
                    if r["family"].startswith("chain-") or set(command.split("+"))=={"fillet","chamfer"}:
                        chain.append(operation)
                        assert calls[:len(chain)]==chain
        assert seen=={p.name for p in root.glob("*.part")}
        if results[r["id"]][0]=="pass":
            assert edits==set(command.split("+"))
            tier = results[r["id"]][1]
            if tier=="refused-as-allowed":
                # B18 only. Never promote a refusal to strict geometry or expand on it.
                assert r["family"]=="invalid-blend-sizes" and len(seen)==2
                assert re.search(r" = (fillet|chamfer)\(edges\(near: .*\),0\.0\)",text)
            else:
                assert tier=="1e-7", (r["id"],tier)


def run(manifest, root, phase):
    items = inventory(ROOT/"suite")
    rows = read(manifest)
    assert len({r["id"] for r in rows})==len(rows)
    assert all(not items[r["id"]]["excluded"] for r in rows)
    pilots = [r for r in rows if r["phase"]=="pilot"]
    assert sorted(Counter(r["family"] for r in pilots).values())==[3,3,3]
    if phase=="pilot":
        chosen = pilots
    else:
        verdict = {r["id"]:(r["outcome"],r["result"]) for r in read(root/"pilot"/"outcomes.csv")}
        audit(root/"pilot",pilots,verdict)
        wins = Counter(r["family"] for r in pilots if verdict[r["id"]]==("pass","1e-7"))
        chosen = [r for r in rows if r["phase"]=="expand" and wins[r["family"]]==3]
    if not chosen:
        print("No qualified additions")
        return
    folder = (root/phase).resolve()
    folder.mkdir(parents=True)
    ids = sorted(r["id"] for r in chosen)
    env = dict(os.environ,PARTDOWN_CASES=str(folder/"cases"),PARTDOWN_TIMEOUT="60",
               PARTDOWN_COVERAGE_TRIAL="direct",
               PARTDOWN_DIRECT_BATCH=manifest.stem,
               PARTDOWN_DIRECT_SHELF="transverse" if manifest.stem=="shelves" else "near",
               PARTDOWN_DIRECT_TAPER="turned" if manifest.stem in ("frustums","turned","components") else "draft",
               PARTDOWN_DIRECT_ROOTS="sharp" if manifest.stem in ("shoulders","meridians") else "original")
    assert not any(env.get(k) for k in ("PARTDOWN_OCCT_POINTS","PARTUP_POINT_EDGES",
                   "PARTDOWN_FAMILY_PILOT","PARTDOWN_SECTIONS_TRIAL","PARTDOWN_HEALING_TRIAL",
                   "PARTDOWN_CONTACTS_TRIAL"))
    live = batch(ids,dict(env,PARTDOWN_SUITE_MODE="record"),env["PARTUP"],"3.1.1",folder)
    audit(folder,chosen,live)
    print("live",Counter(v[:2] for v in live.values()),flush=True)
    driver = json.dumps([str(ADAPTER.with_name("partup-driver"))])
    replay = batch(ids,dict(env,PARTDOWN_SUITE_MODE="replay"),driver,"3.1.1",folder)
    audit(folder,chosen,replay)
    for i in ids:
        if live[i][:2]!=replay[i][:2]:
            raise AssertionError((i,live[i],replay[i]))
    write(folder,items,replay)
    groups = defaultdict(Counter)
    for r in chosen:
        groups[r["family"]][replay[r["id"]][1]] += 1
    print("verified",dict(groups),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("phase",choices=("pilot","expand"))
    args = parser.parse_args()
    run(args.manifest,args.output,args.phase)
