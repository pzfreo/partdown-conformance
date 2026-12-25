"""Read only feature input JSON, including single edits in a Springcraft chain."""
import csv
import json
import sys

if __name__=="__main__":
    rows=[]
    for line in sys.stdin:
        name,raw=line.split(" ",1)
        feature=json.loads(raw)
        rows.append((name,feature["act"],len(feature["points"])))
    assert len(rows)==len({r[0] for r in rows})==47
    out=csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["id","operation","witnesses"])
    out.writerows(sorted(rows))
