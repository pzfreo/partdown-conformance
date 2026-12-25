"""Check the archived manifests and count strict direct edits without a compiler."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from io import StringIO

from check import archive, read
from inventory import HERE, OPS, main as inventory


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    regenerated = StringIO()
    with redirect_stdout(regenerated):
        inventory()
    assert regenerated.getvalue() == (HERE/"coverage.csv").read_text(), "stale coverage.csv"
    attempted = {}
    retries = []
    phases = Counter()
    groups = sorted(p.parent.parent.name for p in HERE.glob("*/pilot/outcomes.csv"))
    for name in groups:
        manifest = {r["id"]:r for r in read(HERE/(name+".csv"))}
        for phase in ("pilot", "expand"):
            _, results, _ = archive(name, phase)
            for i,result in results.items():
                parent = manifest[i].get("retry_of")
                if parent:
                    retries.append((i,parent,result))
                else:
                    assert i not in attempted, f"duplicate case in {name}/{phase}"
                    attempted[i] = (name,result)
            phases[phase] += len(results)
    assert len({i for i,_,_ in retries})==len(retries)
    for i,parent,result in retries:
        name,previous = attempted[i]
        assert parent==name and previous[1]!="1e-7"
        if result==("pass","1e-7"):
            attempted[i] = (name,result)
    attempted = {i:v for i,(_,v) in attempted.items()}
    with (HERE/"coverage.csv").open(newline="") as f:
        entries = list(csv.DictReader(f))
    rows = [r for r in entries if r["variant_result"]]
    remaining = [r for r in entries if not r["variant_result"]
                 and r["original_calls"] != r["original_edits"]]
    assert {r["id"] for r in rows} == attempted.keys()
    for r in rows:
        assert attempted[r["id"]][1] == r["variant_result"]
        assert int(r["original_calls"]) < int(r["original_edits"]), r["id"]
    print(len(groups), "rounds,", phases["pilot"], "pilots,", phases["expand"], "expansions,", len(retries), "repeat IDs")
    print(len(attempted), "distinct cases,", Counter(tier for _,tier in attempted.values()))
    print(len({r["id"] for r in remaining}), "untried IDs with missing commands,",
          Counter(r["command"] for r in remaining))
    print("command,attempted,strict,strict_edit_files")
    for op in OPS:
        trials = [r for r in rows if r["command"] == op]
        wins = [r for r in trials if r["variant_result"] == "1e-7"]
        print(op, len(trials), len(wins), sum(int(r["variant_edits"]) for r in wins), sep=",")


if __name__ == "__main__":
    main()
