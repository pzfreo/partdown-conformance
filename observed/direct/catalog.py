"""Resolve standalone operation variants by ID, including specialized reductions."""
from collections import Counter
import csv
import json
import re
import sys

from check import HERE, archive, read


def catalog():
    records = {}
    for row in read(HERE/"coverage.csv"):
        key = row["id"],row["command"]
        if row["original_calls"]==row["original_edits"]:
            continue
        if row["variant_result"]:
            records[key] = ("0.2.1",row["command"],row["variant_result"],row["variant_dir"])
        else:
            records[key] = None
    for row in read(HERE/"v022/coverage.csv"):
        key = row["id"],row["command"]
        assert key in records and bool(records[key])==bool(row["retry_of"])
        if records[key]:
            assert records[key][2]!="1e-7"
        records[key] = ("0.2.2",row["command"],row["result"],row["directory"])
    assert all(records.values())
    for manifest in sorted((HERE/"special").glob("*.csv")):
        name = "special/"+manifest.stem
        rows = {row["id"]:row for row in read(manifest)}
        for phase in ("pilot","expand"):
            folder,verdict,_ = archive(name,phase)
            for i,(_,tier) in verdict.items():
                request = rows[i]["request"]
                command = rows[i]["command"]
                case = folder/"cases"/i
                steps = json.loads((case/"index.json").read_text())["steps"]
                edits = {s["file"] for s in steps if s["op"]==request}
                assert edits and (i,request) not in records
                for file in edits:
                    text = (case/file).read_text()
                    assert re.search(r"^ +\w+ = "+command+r"\(",text,re.M)
                records[i,request] = ("0.2.2",command,tier,case.relative_to(HERE))
    for manifest in sorted((HERE/"followup").glob("*.csv")):
        name = "followup/"+manifest.stem
        rows = {row["id"]:row for row in read(manifest)}
        for phase in ("pilot","expand"):
            folder,verdict,_ = archive(name,phase)
            for i,(_,tier) in verdict.items():
                row = rows[i]
                case = folder/"cases"/i
                steps = json.loads((case/"index.json").read_text())["steps"]
                for command in row["command"].split("+"):
                    request = row["request"] or command
                    key = i,request
                    assert bool(row["retry_of"])==(key in records)
                    if key in records:
                        prior = records[key]
                        assert prior[2]!="1e-7"
                        assert str(prior[3])==row["retry_of"]+"/cases/"+i
                    assert any(s["op"]==request and "file" in s for s in steps)
                    if tier=="1e-7" or key not in records:
                        records[key] = ("0.2.2",command,tier,case.relative_to(HERE))
    return records


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    rows = catalog()
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["id","request","version","command","result","directory"])
    by_id = {}
    for (i,request),record in sorted(rows.items()):
        assert by_id.setdefault(i,record[2])==record[2]
        writer.writerow([i,request,*record])
    print(len(rows),"operation rows,",len(by_id),"IDs",Counter(by_id.values()),file=sys.stderr)
