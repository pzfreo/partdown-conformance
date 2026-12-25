"""Cross-check the exclusion sets against the published benchmark and earlier mapping."""
from collections import Counter
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    with (ROOT / path).open(newline="") as f:
        rows = list(csv.DictReader(f))
    table = {r["id"]: r for r in rows}
    assert len(table) == len(rows)
    return table


def main():
    inventory = load("suite/inventory.csv")
    combined = load("results/combined/outcomes.csv")
    historical = load("springcraft.csv")
    families = load("observed/families/inventory.csv")
    unmapped = set((ROOT / "original/unmapped-invalid.ids").read_text().splitlines())
    assert len(inventory) == 5217
    assert inventory.keys() == combined.keys() == historical.keys()
    ids = {i for i, r in inventory.items() if r["excluded"]}
    assert ids == {i for i, r in combined.items() if r["outcome"] == "excluded"}
    assert unmapped <= ids and len(unmapped) == 190
    rows = []
    for i in sorted(ids):
        category = inventory[i]["category"]
        reason = inventory[i]["excluded"]
        assert reason == combined[i]["reason"]
        assert category == combined[i]["category"] == families[i]["category"]
        if reason == "STEP fixture":
            assert category == "step" and i not in unmapped
            previous = "STEP input"
        else:
            assert reason == "unverified rejection policy"
            previous = "Unmapped invalid input" if i in unmapped else "Mapped rejection"
        assert historical[i]["outcome"] == ("pass" if previous == "Mapped rejection" else "excluded")
        rows.append((i, category, families[i]["family"], reason, previous))
    assert Counter(r[-1] for r in rows) == {
        "STEP input": 179, "Unmapped invalid input": 190, "Mapped rejection": 59
    }
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "category", "family", "exclusion", "earlier_adapter_group"])
    writer.writerows(rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
