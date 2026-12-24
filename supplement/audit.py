"""Join frozen and supplementary inputs by exact ID. No geometry scores here."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def audit(inputs, output):
    with (ROOT / "coverage.tsv").open() as f:
        old = list(csv.DictReader(f, delimiter="\t"))
    require(len(old) == len(set(r["id"] for r in old)) == 5217, "original IDs")
    expected = {r["id"] for r in old if not r["programs"]}
    rows = json.loads((inputs / "index.json").read_text())
    require(
        len(rows) == len(expected) == 3150 and {r["id"] for r in rows} == expected,
        "additional IDs",
    )
    index = {r["id"]: r for r in rows}
    invalid = set((ROOT / "original/unmapped-invalid.ids").read_text().splitlines())
    require(
        {r["id"] for r in rows if r["kind"] == "rejection"} == invalid,
        "rejection partition",
    )
    legacy = defaultdict(list)
    with tarfile.open(ROOT / "results/expanded.tar.gz") as tar:
        for m in tar:
            if m.isfile() and m.name.endswith(".part"):
                key = Path(m.name).stem.split("--")[0]
                legacy[key].append(m.name)
    require(set(legacy) == {r["id"] for r in old if r["programs"]}, "legacy archive")
    require(sum(map(len, legacy.values())) == 5452, "frozen files")
    seen = set()
    counts = Counter()
    with output.open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "category", "collection", "role", "files"])
        for item in sorted(old, key=lambda r: r["id"]):
            key = item["id"]
            category = item["category"]
            if key in legacy:
                w.writerow(
                    [
                        key,
                        category,
                        "frozen",
                        item["programs"],
                        ",".join(sorted(legacy[key])),
                    ]
                )
                continue
            r = index[key]
            files = r["files"]
            require(files and r["kind"] != "gap" and r["category"] == category, key)
            if r["kind"] == "query-input":
                require(r["query"], key)
            for name, digest in files.items():
                path = Path(name)
                require(
                    len(path.parts) == 2
                    and not path.is_absolute()
                    and path.parts[0]
                    in {"basic", "point-edges", "direct", "precision", "exchange"},
                    name,
                )
                require(
                    name not in seen
                    and path.name.startswith(key + "--")
                    and path.suffix == ".part",
                    name,
                )
                seen.add(name)
                data = (inputs / path).read_bytes()
                require(
                    sha256(data).hexdigest() == digest
                    and data.startswith(b"partdown 2"),
                    name,
                )
                if path.parent.name == "exchange":
                    dep = f"exchange/{key}.step"
                    require(
                        dep in r["dependency"]
                        and f'readStep("{key}.step"'.encode() in data,
                        name,
                    )
                    if r["source"] == "suite" or (inputs / dep).exists():
                        require(
                            sha256((inputs / dep).read_bytes()).hexdigest()
                            == r["dependency"][dep],
                            dep,
                        )
                    else:
                        require(key.startswith("step-nist-"), key)
                counts[path.parts[0]] += 1
            w.writerow(
                [key, category, "supplement", r["kind"], ",".join(sorted(files))]
            )
    require(
        {p.relative_to(inputs).as_posix() for p in inputs.rglob("*.part")} == seen,
        "unindexed file",
    )
    print("Original IDs", len(old), "frozen", len(legacy), "supplement", len(index))
    print("Additional files", len(seen), counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    audit(**vars(parser.parse_args()))
