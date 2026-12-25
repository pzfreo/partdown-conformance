"""Compare each recorded edit with earlier stock programs in its own case."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def classify(row, folder, step, text, prior):
    request, command = row["request"], row["command"]
    if request == "draft":
        code = text
        if "tool" in step:
            code += (folder / step["tool"]).read_text()
        assert re.search(r"\bextrude\([^\n]*\bdraft\s*:", code)
        return "extrusion draft"
    call = rf"\w+\s*=\s*{command}\s*\("
    if not re.search("^ +" + call, text, re.M):
        tools = re.findall(r'part\("(tool-[0-9a-f]{64}\.part)"\)', text)
        assert tools and all(re.search("^ +" + call, (folder / t).read_text(), re.M) for t in tools)
        return "cutter operation"
    if command == "offset":
        return "sketch offset"
    if request != command:
        return "specialized reduction"
    lines = text.rstrip().splitlines()
    assert lines[-1] == "}"
    if not re.match("  " + call, lines[-2]):
        return "later construction"
    if "\n".join(lines[:-2] + ["}"]) in prior:
        return "one appended line"
    return "stock unconfirmed"


def main():
    by_id = defaultdict(set)
    with (HERE / "catalog/variants.csv").open() as f:
        reader = csv.DictReader(f)
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(reader.fieldnames + ["edit_files", "structure"])
        for row in reader:
            folder = HERE / row["directory"]
            index = json.loads((folder / "index.json").read_text())
            assert index["case"] == row["id"]
            prior = set()
            edits = {}
            for step in index["steps"]:
                if "file" not in step:
                    assert step["op"] != row["request"]
                    continue
                name = step["file"]
                text = (folder / name).read_text()
                if step["op"] == row["request"] and name not in edits:
                    edits[name] = classify(row, folder, step, text, prior)
                prior.add(text.rstrip())
            assert edits
            kinds = set(edits.values())
            by_id[row["id"]].update(kinds)
            writer.writerow([*row.values(), len(edits), " | ".join(sorted(kinds))])
    assert len(by_id) == 1602
    print(Counter(tuple(sorted(s)) for s in by_id.values()), file=sys.stderr)


if __name__ == "__main__":
    main()
