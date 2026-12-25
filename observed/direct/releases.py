"""Audit the 0.2.2 follow-up and emit only its direct-operation records."""
from collections import Counter
import csv
import sys

from check import HERE, archive, read
from inventory import count


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    baseline = {(r["id"],r["command"]):r for r in read(HERE/"coverage.csv")}
    wins = {i for (i,_),r in baseline.items() if r["variant_result"]=="1e-7"}
    tried = {i for (i,_),r in baseline.items() if r["variant_result"]}
    missing = {key for key,r in baseline.items()
               if not r["variant_result"] and r["original_calls"]!=r["original_edits"]}
    results = {}
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["id","command","phase","retry_of","result","edit_files","directory"])
    for path in sorted((HERE/"v022").glob("*/pilot/outcomes.csv")):
        group = path.parent.parent.relative_to(HERE).as_posix()
        manifest = {r["id"]:r for r in read(HERE/(group+".csv"))}
        for phase in ("pilot","expand"):
            folder,verdict,_ = archive(group,phase)
            for i,(outcome,tier) in sorted(verdict.items()):
                row = manifest[i]
                assert i not in results and i not in wins
                if tier=="refused-as-allowed":
                    assert group=="v022/relief" and row["family"]=="invalid-blend-sizes"
                    assert outcome=="pass"
                else:
                    assert (outcome=="pass") == (tier=="1e-7")
                results[i] = tier
                case = folder/"cases"/i
                for op in row["command"].split("+"):
                    ref = baseline[i,op]
                    if row["retry_of"]:
                        assert ref["variant_dir"].startswith(row["retry_of"]+"/")
                    else:
                        assert (i,op) in missing
                        missing.remove((i,op))
                    calls,edits = count(case,op)
                    assert calls==edits and edits>0
                    writer.writerow([i,op,phase,row["retry_of"],tier,edits,case.relative_to(HERE)])
    strict = {i for i,tier in results.items() if tier=="1e-7"}
    print("0.2.2 follow-up",Counter(results.values()),file=sys.stderr)
    print("Across releases",len(wins|strict),"strict,",len(tried|results.keys()),
          "attempted,",len({i for i,_ in missing}),"untried",file=sys.stderr)


if __name__=="__main__":
    main()
