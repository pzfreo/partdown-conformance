"""Reconcile NIST attempts by public input across live and replay archives."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

from surfaces import identity

observed = Path(__file__).resolve().parents[2] / "observed"


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def main():
    ledger = {r["id"]: r["supplement_result"] for r in rows(observed / "supplements.csv")
              if r["id"].startswith("step-nist-")}
    attempts = defaultdict(list)
    sources = {}
    for selection in sorted((observed / "exchange").glob("*/selection.csv")):
        folder = selection.parent / "pilot"
        live, replay = [
            {r["id"]: r for r in rows(folder / name)}
            for name in ("live.csv", "outcomes.csv")
        ]
        for item in rows(selection):
            key = item["id"]
            if key not in ledger:
                continue
            name = item["source"].removeprefix("nist/")
            assert identity(name) == key and sources.setdefault(key, name) == name
            assert item["phase"] == "pilot"
            pair = live[key]["outcome"], live[key]["result"]
            assert pair == (replay[key]["outcome"], replay[key]["result"])
            case = folder / "cases" / key
            step, = json.loads((case / "index.json").read_text())["steps"]
            assert step["op"] == "read"
            if pair == ("pass", "1e-7"):
                assert (case / step["file"]).is_file()
                result = "Q1+Q2"
            else:
                assert pair == ("unsupported", "unsupported") and step["unsupported"]
                result = "reader unsupported"
            attempts[key].append((selection.parent.name, result))
    assert attempts.keys() == ledger.keys() and len(ledger) == 33
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "source", "live_and_replay", "pilot_history"])
    for key in sorted(ledger, key=sources.get):
        history = attempts[key]
        passed = any(r == "Q1+Q2" for _, r in history)
        assert ledger[key] == ("Q1+Q2" if passed else "")
        writer.writerow([key, sources[key], ledger[key] or "reader unsupported",
                         " | ".join(f"{s} ({r})" for s, r in history)])


if __name__ == "__main__":
    main()
