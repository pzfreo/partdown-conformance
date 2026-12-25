"""Reconcile strict solids with the original permitted refusals, once per ID."""
import csv
import json
import sys

from check import HERE, ROOT, plan, read, verify


def requests(folder, case):
    index = json.loads((folder/"index.json").read_text())
    assert index["case"] == case
    return [(step["op"], step["request"]) for step in index["steps"]]


def main():
    cases = read(ROOT/"observed/families/coverage/cases.csv")
    assert len(cases) == len({r["id"] for r in cases}) == 5217
    credited = {r["id"] for r in cases if r["combined_result"] == "refused-as-allowed"}
    strict = {r["id"] for r in cases if "1e-7" in (r["combined_result"], r["isolated_result"])}
    assert len(credited) == 12 and strict.isdisjoint(credited)
    records = {}
    for phase, ids in plan().items():
        folder = HERE/phase
        assert sum(verify(folder, ids).values()) == len(ids)
        for case in ids:
            records[case] = ("0.2.2", folder/"cases"/case)
    direct = HERE.parent/"direct"
    for row in read(direct/"catalog/variants.csv"):
        case = row["id"]
        if row["result"] != "1e-7":
            continue
        assert case in strict or case in credited
        if case in credited and case not in records:
            records[case] = (row["version"], direct/row["directory"])
    assert records.keys() == credited
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["id", "combined_result", "version", "solid_result", "index"])
    for case, (version, folder) in sorted(records.items()):
        original = requests(ROOT/"suite/cases"/case, case)
        assert original and original == requests(folder, case)[:len(original)]
        row, = [r for r in read(folder.parents[1]/"outcomes.csv") if r["id"] == case]
        assert (row["outcome"], row["result"]) == ("pass", "1e-7")
        assert all((folder/s["file"]).is_file()
                   for s in json.loads((folder/"index.json").read_text())["steps"])
        out.writerow([case, "refused-as-allowed", version, row["result"],
                      (folder/"index.json").relative_to(ROOT)])
    print(len(strict | credited), "distinct strict solids across records", file=sys.stderr)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
