"""Check the recorded attachment matrices independently at both ends of every pole."""
import json
from math import dist
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root/"diagnostics"), str(root/"observed"), str(root/"suite")]
from projected.check import check, cross, dot, parse
from families.projected import audit
from protocol import digest
from replay import lookup


def inputs(name):
    with (root/"target"/("placement-"+name)).open() as f:
        return {i:json.loads(line) for i, line in (row.split(" ", 1) for row in f)}


def poles(p):
    return p["profile"][0][0]["spline"]["ctrl"]


def check_copy(text, a, b):
    # Read the inverse attachment directly. In the cutter's own system its
    # control points must be the first operand's original XY coordinates.
    errors = []
    frames = re.findall(r"copy\d+ = cut\(import: copyTool, origin: place\((.*)\)\)", text)
    assert len(frames) in (1, 2)
    for frame, p in zip(frames, (a, b)[-len(frames):], strict=True):
        values = parse(frame)
        assert len(values) == 9
        origin, z, x = values[:3], values[3:6], values[6:]
        y = cross(z, x)
        f = p["frame"]
        for (u, v), target in zip(poles(p), poles(a), strict=True):
            for end in (0, 1):
                world = [o+u*i+v*j+end*p["height"]*k for o,i,j,k in
                         zip(f["origin"], f["x"], f["y"], f["z"])]
                local = [o+dot(world, axis) for o, axis in zip(origin, zip(x,y,z))]
                errors.append(dist(local, [*target, end*a["height"]]))
    assert max(errors) < 1e-10
    return max(errors)


def main(folder):
    first, second = inputs("first"), inputs("second")
    errors = []
    count = 0
    for index in sorted(folder.glob("cases/*/index.json")):
        case = index.parent
        i = case.name
        a, b = first[i], second[i]
        audit(json.loads(index.read_text()), case)
        entries = lookup(case)
        for p in ([a,b] if i.startswith("spline-prisms-") else [a]):
            path = case/entries[digest(p)]["file"]
            errors.append(check(path.read_text(), case, p))
        if i.startswith("spline-prisms-"):
            union = entries[digest(dict(op="union", a=a, b=b))]
            entry = (case/union["file"]).read_text()
            name, = re.findall(r'use trimTool0 = part\("(.*?)"\)', entry)
            errors.append(check_copy((case/name).read_text(), a, b))
        count += 1
    assert count == 9
    print(count, "cases, maximum error", max(errors))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
