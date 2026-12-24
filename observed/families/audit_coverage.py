"""Summarize archived evidence by ID without running a compiler or judge."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

from rims import HERE, ROOT, ROUNDS, EXPANSIONS, plan

sys.path.insert(0, str(HERE.parent))
from worker import validate  # noqa: E402


def rows(path):
    with (HERE / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def by_id(path):
    data = rows(path)
    result = {row["id"]: row for row in data}
    assert len(data) == len(result)
    return result


def audit():
    base = by_id(ROOT / "results/combined/outcomes.csv")
    inventory = by_id("inventory.csv")
    survey = by_id("reports/results.csv")
    assert len(base) == 5217 and len(inventory) == 2387
    assert survey.keys() == {i for i, r in inventory.items() if r["sample"]}
    families = {i: row["family"] for i, row in inventory.items()}
    assert Counter(families[i] for i in survey) == dict.fromkeys(families.values(), 3)
    assert len(set(families.values())) == 38
    assert by_id("reports/negative.csv").keys() == {
        i for i, r in survey.items() if r["trial"] == "blocked"
    }
    stages = defaultdict(list)
    for stage in ("reports/holdout", "largest/outcomes", "rims/outcomes"):
        for i in by_id(stage+".csv"):
            stages[families[i]].append(stage.split("/")[0])
    wins = set()
    seen = set()
    coverage = (*ROUNDS, *EXPANSIONS)
    for name in ("sections", "healing", "deletions", "contacts", *coverage):
        folder = HERE / ("coverage" if name in coverage else "") / name
        outcomes = by_id(folder / "outcomes.csv")
        ids, extra = plan(name)
        assert outcomes.keys() == ids.keys() and not seen.intersection(ids)
        seen.update(ids)
        assert {p.name for p in (folder / "cases").iterdir()} == ids.keys()
        for i, r in outcomes.items():
            assert families[i] == ids[i] and base[i]["outcome"] != "pass"
            stages[ids[i]].append(name)
            if r["outcome"] == "pass":
                assert r["result"] == "1e-7"
                wins.add(i)
            index = folder / "cases" / i / "index.json"
            record = json.loads(index.read_text())
            assert record["case"] == i
            files = {s["file"] for s in record["steps"] if "file" in s}
            assert files == {p.name for p in index.parent.glob("*.part")}
            if name in coverage:
                for file in files:
                    validate((index.parent / file).read_text())
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["family", "inventory", "combined_pass", "unsupported", "excluded",
                     "fail", "refused", "initial_samples", "follow_up", "isolated_strict",
                     "remaining_unsupported_without_isolated_pass"])
    for family, size in Counter(families.values()).most_common():
        group = {i for i in families if families[i] == family}
        count = Counter(base[i]["outcome"] for i in group)
        assert count["excluded"] == size or stages[family]
        assert sum(count.values()) == size
        outstanding = sum(base[i]["outcome"] == "unsupported" for i in group-wins)
        writer.writerow([family, size, *[count[k] for k in
                         ("pass", "unsupported", "excluded", "fail", "refused")],
                         len(group & survey.keys()), " ".join(dict.fromkeys(stages[family]))
                         or "excluded survey only", len(group & wins), outstanding])
    print("Isolated strict passes by previous outcome",
          Counter(base[i]["outcome"] for i in wins), file=sys.stderr)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable audit assertions")
    audit()
