"""Offline inspection of only the nine frozen requests. No judge or compiler."""

import argparse
import gzip
import json
import math
from pathlib import Path
import sys

from rims import HERE, plan

sys.path.insert(0, str(HERE.parent))
from families.healing import Gap, render  # noqa: E402


def witnesses(p):
    # The turn is axially symmetric. Choose azimuth zero for the offline
    # witnesses, using the face interiors in the pinned Springcraft generators.
    loop, = p["profile"]
    if len(loop) == 3:
        rz = [(1.5, 3)]
    else:
        outer, low = loop[2]["line"][0]
        inner, high = loop[4]["line"][0]
        rz = [(inner, (low + high) / 2)]
        if len(loop) == 6:
            rz.append((inner / 2, high))
        else:
            rz.extend([((outer + inner) / 2, z) for z in (low, high)])
    f = p["frame"]
    return [[o + r*x + z*k for o, x, k in zip(f["origin"], f["x"], f["z"])]
            for r, z in rz]


def inspect(folder, write):
    if not __debug__:
        raise ValueError("enable evidence assertions")
    ids, rest = plan("healing")
    assert len(ids) == 9 and not rest
    with gzip.open(HERE / "reports/models.json.gz") as src:
        models = {r["id"]: r["a"] for r in json.load(src)["cases"] if r["id"] in ids}
    assert models.keys() == ids.keys()
    if write:
        folder.mkdir()
    files = set()
    for case, p in sorted(models.items()):
        if ids[case] == "Face deletion and healing":
            edit = dict(op="direct", action="delete_faces", a=p,
                        points=witnesses(p), values=[])
            for name, request in [("stock", p), ("healed", edit)]:
                text = render(request)
                path = folder / f"{case}-{name}.part"
                files.add(path)
                if write:
                    path.write_text(text)
                else:
                    assert path.read_text() == text
            print(case, "stock and healed source validated")
            continue
        try:
            render(p)
        except Gap as exc:
            print(case, exc)
        else:
            raise AssertionError("review new translation before use")
        while "a" in p:
            p = p["a"]
        if p["kind"] == "slab":
            assert p["knots_v"] == [0]*4 + [1]*4
            a, b, c, _ = p["heights"][0]
            assert a - 2*b + c != 0
            print("  first boundary second difference", a - 2*b + c)
        elif p["kind"] == "sweep":
            print("  bends", [s["arc"] for s in p["path"] if "arc" in s])
        else:
            assert p["kind"] == "sweep_path"
            print("  path controls", p["path"]["ctrl"], "turns", p["twist"]/math.tau)
    assert len(files) == 6 and files == set(folder.glob("*.part"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", type=Path, help="fresh output directory")
    args = parser.parse_args()
    inspect(args.write or HERE / "healing/programs", bool(args.write))
