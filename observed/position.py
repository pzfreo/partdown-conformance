"""Reconcile strict passes, other successes and blockers without running cases."""
from collections import Counter
from math import ceil

from supplements import read


def main():
    cases = read("families/coverage/cases.csv")
    formed = read("formed/coverage.csv")
    extra = read("supplements.csv")
    modelling = read("families/coverage/open.csv")
    excluded = read("open_supplements.csv")
    assert len(cases) == 5217
    assert {i for i,r in cases.items() if r["combined"] == "excluded"} == extra.keys()
    assert {i for i,r in cases.items() if r["combined_result"] == "refused-as-allowed"} == formed.keys()
    assert all(r["solid_result"] == "1e-7" for r in formed.values())
    strict = {i for i,r in cases.items() if "1e-7" in (r["combined_result"],r["isolated_result"])}
    assert strict.isdisjoint(formed) and strict.isdisjoint(extra)
    assert cases.keys() - strict - formed.keys() - extra.keys() == modelling.keys()
    assert {i for i,r in extra.items() if not r["supplement_result"]} == excluded.keys()
    results = Counter(r["supplement_result"] for r in extra.values() if r["supplement_result"])
    assert results.keys() <= {"1e-7", "Q1+Q2", "refused-as-required"}
    results["1e-7"] += len(strict) + len(formed)
    blockers = Counter(r["classification"] for group in (modelling,excluded) for r in group.values())
    total, passed = len(cases), sum(results.values())
    assert passed + sum(blockers.values()) == total
    for group in (results,blockers):
        for name,n in group.most_common():
            print(f"{name}: {n}")
    print(f"Across builds: {passed}/{total} ({passed/total:.2%})")
    evidence = blockers["Insufficient language evidence"]
    print(f"If only evidence gaps remained: {total-evidence}/{total} ({1-evidence/total:.2%})")
    for target in (95,100):
        needed = ceil(target*total/100)-passed
        print(f"For {target}%: {needed} more IDs including at least {max(0,needed+passed+evidence-total)} current evidence gaps")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
