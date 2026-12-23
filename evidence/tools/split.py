"""Produce two disjoint sets from each of the two published input directories."""

import argparse
import csv
import hashlib
import json
import re
from decimal import Decimal as D
from pathlib import Path

from rewrite import Gap, V, frame, pair, placed, primitives, rewrite


def digest(data):
    return hashlib.sha256(data).hexdigest()


NUMBER = r"-?\d+(?:\.\d+)?"
POINT = rf"\[{NUMBER},{NUMBER}\]"
MIXED_PATH = re.compile(
    rf"    r\d+_\d+ = path\({POINT}(?:,line\({POINT}\)|,arc\({POINT},through:{POINT}\))+\)"
)
PAIRED_RIMS = re.compile(
    r"  finish = fillet\(edges\(body0\.start \+ body0\.end,body0\.sides\),(\d+(?:\.\d+)?)\)"
)


def dependencies(t, reject, *, frames_checked=False):
    rules = set()
    if "place(" in t and not frames_checked:
        rules.update(["R030", "R031"])
    if "polygon(" in t:
        rules.add("R039")
    if "corner:" in t:
        rules.add("R041")
    if " - " in t and any(s.count(" - ") > 1 for s in t.splitlines()):
        rules.add("R054")
    # Preserve the original grouping for the ledger. For translated
    # programs only exact, validated full turns discharge rotary rules.
    for line in t.splitlines():
        if "line(" in line and not (frames_checked and MIXED_PATH.fullmatch(line)):
            rules.add("R048")
        if "edges(" in line and not (frames_checked and PAIRED_RIMS.fullmatch(line)):
            rules.update(["R108", "R109", "R110"])
        if frames_checked and ROTARY.fullmatch(line):
            continue
        if "outside:true" in line and ("depth:" in line or "axis:" in line):
            rules.add("R074")
            if "depth:" in line:
                rules.add("R071")
        if "axis:" in line and "body0 = revolve(" not in line:
            rules.add("R079")
    if "angle:" in t:
        rules.update(["R008", "R079"])
    if "shell(" in t:
        rules.update(["R029", "R085"])
    if reject:
        rules.add("rejection policy")
    return " ".join(sorted(rules))


def contact_guard(text):
    # On a common meridian these cases need either several sketch islands
    # or a self-contacting wire. R035 does not settle those cases.
    rows = text.splitlines()[2:-1]
    if len(rows) != 4 or not all("axis:y" in line for line in rows[1::2]):
        return
    if "on xz(" not in rows[0] or "on xz(" not in rows[2]:
        return
    a, b = [s.split("section = ")[1].split(" }")[0] for s in rows[::2]]

    def ball(expr):
        if not expr.startswith("path(") or expr.count("arc(") != 1 or "line(" in expr:
            return None
        p, q, t = map(pair, re.findall(V, expr))
        return (p[0], t[1], (q[1] - p[1]) / 2)

    m, n = ball(a), ball(b)
    if not n:
        return
    x, z, r = n
    if "revolve(" in rows[3]:
        if m and abs(m[0] - x) >= m[2] + r - D("1e-12"):
            raise Gap(
                "Touching or disconnected sphere sections require a split meridian (R035)"
            )
        if a.startswith("circle("):
            _, minor, cx, cz = primitives(a)
            if (x - cx) ** 2 + (z - cz) ** 2 >= (r + minor) ** 2:
                raise Gap(
                    "Separate torus and ball sections require multiple sketch islands (R035)"
                )
    if "cut(" in rows[3] and "outside:" not in rows[3] and a.startswith("polygon("):
        pts = list(map(pair, re.findall(V, a[9:-2])))
        for (u, v), (s, t) in zip(pts, pts[1:] + pts[:1]):
            dx, dy = s - u, t - v
            den = dx * dx + dy * dy
            if not den:
                continue
            along = ((x - u) * dx + (z - v) * dy) / den
            if (
                0 < along < 1
                and abs(((x - u) * dy - (z - v) * dx) ** 2 - r * r * den)
                < D("1e-11") * den * r * r
            ):
                raise Gap("Tangent ball and cone leave a pinched meridian (R035)")


ROTARY = re.compile(
    r"  body(\d+) = (?:revolve\(plan\1,axis:[xy],at:-?\d+(?:\.\d+)?"
    r"|cut\(plan\1,axis:y,at:-?\d+(?:\.\d+)?(?:,outside:true)?)\)"
)


def validate(text):
    allowed = {
        "place",
        "xy",
        "yz",
        "xz",
        "rect",
        "circle",
        "path",
        "arc",
        "line",
        "edges",
        "fillet",
        "cut",
        "extrude",
        "revolve",
    }
    assert set(re.findall(r"\b(\w+)\(", text)) <= allowed
    for s in text.splitlines():
        if "axis:" in s or "revolve(" in s:
            assert ROTARY.fullmatch(s)
        elif "outside:" in s:
            assert re.fullmatch(r"  body\d+ = cut\(plan\d+,outside:true\)", s)
        if "edges(" in s or "fillet(" in s:
            rims = PAIRED_RIMS.fullmatch(s)
            height = re.search(r"  body0 = extrude\(plan0,(\d+(?:\.\d+)?)\)\n", text)
            assert rims and height and 0 < 2 * D(rims[1]) < D(height[1])
            assert text.count("  sketch ") == 1 and " on xy(" in text
        if "line(" in s:
            assert "arc(" in s and MIXED_PATH.fullmatch(s)
        if "arc(" in s:
            assert s.count("arc(") == s.count("through:")
    if "place(" in text:
        assert (
            text.count("place(")
            == text.count(" on place(")
            == sum(
                " on place(" in line and line.startswith("  sketch ")
                for line in text.splitlines()
            )
        )
        for block in text.split("  sketch ")[1:]:
            if "place(" in block:
                frame(block.split(" on ")[1].split(" {")[0])
                action = block.split("  }\n")[1].splitlines()[0]
                if ROTARY.fullmatch(action):
                    assert "axis:y," in action
                    continue
                assert re.fullmatch(
                    r"  body[0-9]+ = (extrude\(plan[0-9]+,[0-9.]+\)|cut\(plan[0-9]+,(from:-[0-9.]+,)?depth:[0-9.]+\))",
                    action,
                )
    assert not dependencies(text, False, frames_checked=True)


def build(src, dst):
    dst.mkdir(parents=True, exist_ok=False)
    rows = []
    for collection, folder in [("expanded", "expanded"), ("shared", "cases")]:
        root = src / folder
        manifest = (root / "manifest.json").read_bytes()
        m = json.loads(manifest)
        tracks = {"observed": [], "inferred": []}
        for group in tracks:
            (dst / collection / group).mkdir(parents=True)
        (dst / collection / "manifest.json").write_bytes(manifest)
        for e in m["entries"]:
            name = e["stem"] + ".part"
            data = (root / name).read_bytes()
            original = data.decode()
            rules = dependencies(original, e.get("reject"))
            reason = ""
            try:
                if rules:
                    candidate = rewrite(original, e.get("reject"))
                    try:
                        contact_guard(original)
                    except Gap:
                        # Keep the guard on merged sketches. R079a lets us
                        # sweep the two simple regions independently instead.
                        candidate = placed(original)
                    content = candidate.encode()
                else:
                    content = data
                validate(content.decode())
                track = "observed"
            except Gap as exc:
                reason = str(exc)
                track = "inferred"
                content = data
            (dst / collection / track / name).write_bytes(content)
            tracks[track].append(e)
            rows.append(
                {
                    "collection": collection,
                    "program": e["stem"],
                    "source_id": e["id"],
                    "family": e["family"],
                    "track": track,
                    "changed": int(data != content),
                    "original_dependencies": rules,
                    "reason": reason,
                    "original_sha256": digest(data),
                    "output_sha256": digest(content),
                }
            )
        for group, entries in tracks.items():
            (dst / collection / group / "manifest.json").write_text(
                json.dumps(dict(m, entries=entries)) + "\n"
            )
        print(collection, [(k, len(v)) for k, v in tracks.items()])
    with (dst / "ledger.csv").open("w") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    build(a.source, a.output)
