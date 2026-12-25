"""Reconcile all recorded rounds with their frozen expansion plans, offline."""
import argparse
import csv
from collections import defaultdict
import sys

from rims import ROUNDS, EXPANSIONS, GEOMETRY, HERE, plan


def read(name):
    with (HERE/"coverage"/name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def outcomes(stage):
    records = read(stage + "/outcomes.csv")
    ids, extra = plan(stage)
    assert not extra and set(ids) == {r["id"] for r in records}
    assert len(ids) == len(records)
    return {r["id"] for r in records if (r["outcome"], r["result"]) == ("pass", "1e-7")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, default=len(ROUNDS), choices=range(52,len(ROUNDS)+1))
    parser.add_argument("--small-corner",action="store_true",
                        help="include the later round 87 small-corner alternative")
    parser.add_argument("--middle-corner",action="store_true",
                        help="include the round 87 intermediate corner alternative")
    parser.add_argument("--small-unit",action="store_true",
                        help="include small corner with unit slope ramps")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["round", "pilot_group", "strict_of_three", "expansion",
                     "additional_attempts", "additional_strict", "pilot_ids"])
    for n in range(1, args.through+1):
        stage = f"round{n}"
        wins = outcomes(stage)
        samples = defaultdict(list)
        for i, group in plan(stage)[0].items():
            samples[group].append(i)
        assert sorted(map(len, samples.values())) == [3, 3, 3]
        expanded = defaultdict(dict)
        for batch, parent in EXPANSIONS.items():
            if parent != stage or batch == "extend19circles":
                continue  # Circles pool samples from two rounds. Count them separately.
            passes = outcomes(batch)
            for i, family in plan(batch)[0].items():
                key = GEOMETRY[stage](i) if stage in GEOMETRY else family
                assert key in samples and i not in samples[key]
                expanded[key][i] = i in passes
        for group, ids in sorted(samples.items()):
            additional = expanded[group]
            strict = len(wins.intersection(ids))
            assert not additional or strict == 3
            writer.writerow([stage, group, strict, f"extend{n}" if additional else "",
                             len(additional), sum(additional.values()), " ".join(sorted(ids))])
        alternatives = []
        if n==84 and args.through>=85:
            alternatives.append("round84/wide")
        if n==87 and args.small_corner:
            alternatives.append("round87/small")
        if n==87 and args.middle_corner:
            alternatives.append("round87/middle")
        if n==87 and args.small_unit:
            alternatives.append("round87/small-unit")
        for variant in alternatives:
            # The alternative joins are a complete second trial. Keep
            # triples separate even when they use exactly the same IDs.
            alt = read(variant+"/outcomes.csv")
            assert len(alt)==9 and {r["id"] for r in alt}==set(plan(stage)[0])
            alternate = {r["id"] for r in alt if (r["outcome"],r["result"])==("pass","1e-7")}
            for group, ids in sorted(samples.items()):
                writer.writerow([variant,group,len(alternate.intersection(ids)),
                                 "",0,0," ".join(sorted(ids))])
    assert len(outcomes("extend19circles")) == 1


if __name__ == "__main__":
    main()
