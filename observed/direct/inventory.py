"""Count use of the requested command in distinct archived operation programs."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OPS = ("fillet", "chamfer", "shell", "offset", "draft")


def count(folder, op):
    steps = json.loads((folder/"index.json").read_text())["steps"]
    names = {s["file"] for s in steps if s["op"]==op and "file" in s}
    matches = 0
    tools = {s["file"]:s["tool"] for s in steps if "tool" in s}
    for name in names:
        code = re.sub(r"//[^\n]*|\x22[^\x22]*\x22", "", (folder/name).read_text())
        if op=="draft":
            if name in tools:
                code += (folder/tools[name]).read_text()
            matches += bool(re.search(r"\bextrude\([^\n]*\bdraft\s*:",code))
        else:
            matches += bool(re.search(r"\b"+op+r"\s*\(",code))
    return matches,len(names)


def main():
    variants = defaultdict(list)
    for manifest in sorted(HERE.glob("*.csv")):
        if manifest.name=="coverage.csv":
            continue
        with manifest.open(newline="") as f:
            for row in csv.DictReader(f):
                folder = HERE/manifest.stem/row["phase"]
                if (folder/"outcomes.csv").is_file():
                    for op in row["command"].split("+"):
                        variants[folder].append(dict(row,command=op))
    records = defaultdict(list)
    for folder,group in variants.items():
        with (folder/"outcomes.csv").open(newline="") as f:
            outcomes = {r["id"]:r for r in csv.DictReader(f)}
        for r in group:
            i,op = r["id"],r["command"]
            if i not in outcomes:
                continue
            m,n = count(folder/"cases"/i,op)
            assert m==n and (n>0 or outcomes[i]["outcome"]!="pass")
            values = [m,n,outcomes[i]["result"],str((folder/"cases"/i).relative_to(HERE))]
            records[i,op].append((folder.parent.name,r.get("retry_of"),values))
    direct = {}
    for key, attempts in records.items():
        # An explicitly linked second construction can supply the first strict
        # result. A failed retry leaves the original outcome in the index.
        (first,values), = [(name,v) for name,parent,v in attempts if not parent]
        retries = [(parent,v) for _,parent,v in attempts if parent]
        if retries:
            (parent,retry), = retries
            assert parent==first and values[2]!="1e-7"
            if retry[2]=="1e-7":
                values = retry
        direct[key] = values
    w = csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["id","command","original_calls","original_edits","variant_calls","variant_edits","variant_result","variant_dir"])
    with (ROOT/"observed/families/coverage/cases.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            i = row["id"]
            folder = (ROOT/row["isolated_index"]).parent if row["isolated"]=="pass" else ROOT/"suite/cases"/i
            steps = json.loads((folder/"index.json").read_text())["steps"]
            ops = {s["op"] for s in steps if "file" in s}
            for op in OPS:
                if op in ops or (i,op) in direct:
                    w.writerow([i,op,*count(folder,op),*direct.pop((i,op),[""]*4)])
    assert not direct


if __name__=="__main__":
    main()
