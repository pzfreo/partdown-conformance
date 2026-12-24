"""Summarize archived evidence by ID without running a compiler or judge."""

import argparse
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


def write_index(writer, base, families, trials):
    """One independent pair of result columns per ID, never a merged verdict."""
    assert base.keys() == by_id(ROOT / "suite/inventory.csv").keys()
    writer.writerow(["id", "category", "historical_family", "combined", "combined_result",
                     "isolated_batch", "isolated", "isolated_result", "isolated_index"])
    for i, row in sorted(base.items()):
        batch, result, tier, path = trials.get(i, ("", "", "", ""))
        assert (ROOT / "suite/cases" / i / "index.json").is_file()
        writer.writerow([i, row["category"], families.get(i, ""), row["outcome"],
                         row["result"], batch, result, tier, path])


def audit(index_only=False):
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
    seen = {}
    trials = {}
    coverage = [stage for number, name in enumerate(ROUNDS, 1)
                for stage in (name, f"extend{number}") if stage in (*ROUNDS, *EXPANSIONS)]
    assert set(coverage) == set(ROUNDS) | set(EXPANSIONS)
    retries = {"round6": "extend2", "round10": "extend5",
               "round22": "extend1", "extend22": "extend1",
               "round23": "extend5", "extend23": "extend5",
               "round24": "extend5", "extend24": "extend5",
               "round11": "extend5", "extend11": "extend5",
               "round12": "extend5", "extend12": "extend5",
               "round13": "extend5", "extend13": "extend5",
               "round15": "extend5", "extend15": "extend5",
               "round16": "extend5", "extend16": "extend5",
               "round17": "extend5", "extend17": "extend5",
               "round18": "extend5", "extend18": "extend5"}
    for name in ("sections", "healing", "deletions", "contacts", *coverage):
        folder = HERE / ("coverage" if name in coverage else "") / name
        outcomes = by_id(folder / "outcomes.csv")
        ids, extra = plan(name)
        assert outcomes.keys() == ids.keys()
        repeated = seen.keys() & ids.keys()
        expected = {"round12": 6, "extend16": 1, "extend17": 5,
                    "round23": 6, "extend23": 4, "round24": 6, "extend24": 2}.get(name, 3)
        assert len(repeated) == (expected if name in retries else 0)
        for i in repeated:
            assert seen[i] == (retries[name], "unsupported") and i not in wins
        seen.update({i: (name, row["outcome"]) for i, row in outcomes.items()})
        assert {p.name for p in (folder / "cases").iterdir()} == ids.keys()
        for i, r in outcomes.items():
            assert families[i] == ids[i] and base[i]["outcome"] != "pass"
            stages[ids[i]].append(name)
            if r["outcome"] == "pass":
                assert r["result"] == "1e-7"
                wins.add(i)
            index = folder / "cases" / i / "index.json"
            trials[i] = (name, r["outcome"], r["result"], index.relative_to(ROOT))
            record = json.loads(index.read_text())
            assert record["case"] == i
            files = {s["file"] for s in record["steps"] if "file" in s}
            assert files == {p.name for p in index.parent.glob("*.part")}
            if name in coverage:
                for file in files:
                    text = (index.parent / file).read_text()
                    # R085a. Validate the two sketches exactly as sections.loft does.
                    suffix = "  body0 = loft([plan0,plan1])\n}\n"
                    if name in ("round7", "extend7") and text.endswith(suffix):
                        assert i.startswith("fillet-variable-")
                        assert text.count("  sketch ") == 2
                        assert all(f"  sketch plan{n} on xy(" in text for n in range(2))
                        text = text[:-len(suffix)] + "}\n"
                    validate(text)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if index_only:
        return write_index(writer, base, families, trials)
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", action="store_true", help="list all 5,217 cases")
    audit(index_only=parser.parse_args().index)
