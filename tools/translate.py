"""Translate seed 1 from export_suite.rs. No dependency on a Partdown compiler."""

import argparse
import json
import math
from collections import Counter
from decimal import Decimal
from pathlib import Path


class Gap(Exception):
    """Preserve an unsupported operation as a coverage gap."""


def num(v):
    if not math.isfinite(v):
        raise Gap("non-finite parameter")
    return format(Decimal(str(v)), "f")


def vec(p):
    return "[" + ",".join(map(num, p)) + "]"


def loop(segments, dx=0, dy=0):
    def point(p):
        return vec([p[0] + dx, p[1] + dy])

    if all("line" in s for s in segments):
        return "polygon([" + ",".join(point(s["line"][0]) for s in segments) + "])"
    commands = []
    for s in segments:
        if "line" in s:
            start, end = s["line"]
            cmd = f"line({point(end)})"
        elif "arc" in s:
            a = s["arc"]
            r, theta, sweep = a["radius"], a["start"], a["sweep"]
            x, y = a["center"]
            if len(segments) == 1 and abs(abs(sweep) - math.tau) < 1e-13:
                return f"circle(r:{num(r)},center:{point([x, y])})"

            def at(t, x=x, y=y, r=r):
                return [x + r * math.cos(t), y + r * math.sin(t)]

            start = at(theta)
            # One three-point arc cannot encode a sweep greater than one turn.
            # Split it so the intentionally overlapping boundary remains invalid.
            count = 3 if abs(sweep) >= math.tau else 1
            cmd = ",".join(
                f"arc({point(at(theta + sweep * (i + 1) / count))},through:{point(at(theta + sweep * (i + 0.5) / count))})"
                for i in range(count)
            )
        else:
            raise Gap("profile " + next(iter(s)))
        if not commands:
            commands.append(point(start))
        commands.append(cmd)
    return "path(" + ",".join(commands) + ")"


def profile(p, dx=0, dy=0):
    return " - ".join(loop(s, dx, dy) for s in p["profile"])


def place(o, z, x):
    return f"place(origin:{vec(o)},z:{vec(z)},x:{vec(x)})"


def sweep(p, name, op):
    if "frame" not in p:
        raise Gap("nested " + p["kind"])
    k, f = p["kind"], p["frame"]
    o, z, x = f["origin"], f["z"], f["x"]
    plane = place(o, z, x)
    cut = op != "join"
    options = ",outside:true" if op == "intersection" else ""
    if k in ("box", "cylinder", "extrude"):
        if k == "box":
            w, d, h = p["size"]
            region = f"rect({num(w)},{num(d)},center:{vec([w / 2, d / 2])})"
        else:
            h = p["height"]
            region = f"circle(r:{num(p['radius'])})" if k == "cylinder" else profile(p)
        if "rounded_profile" in p:
            region = p["rounded_profile"]
        # The source prism spans local Z = 0..h. Ordinary cuts advance
        # inward, so start at +h and travel back to the sketch. The
        # outside intersection has a separate, unchanged convention.
        start = num(-h) if op == "cut" else "0"
        call = (
            f"cut({name},from:{start},depth:{num(h)}{options})"
            if cut
            else f"extrude({name},{num(h)})"
        )
    elif k in ("sphere", "torus", "cone", "revolve"):
        angle = p.get("angle", math.tau)
        # The meridian's local y axis is the source frame's z axis.
        if k == "sphere" or (z == [0, 0, 1] and (angle == math.tau or x == [1, 0, 0])):
            dx, dy = o[0], o[2]
            plane = f"xz({num(-o[1])})"
        else:
            dx = dy = 0
            plane = place(o, [-v for v in f["y"]], x)
        if k == "sphere":
            r = p["radius"]
            region = (
                f"path({vec([dx, dy - r])},arc({vec([dx, dy + r])},"
                f"through:{vec([dx + r, dy])}))"
            )
        elif k == "torus":
            region = f"circle(r:{num(p['minor'])},center:{vec([dx + p['major'], dy])})"
        elif k == "cone":
            top = dy + p["height"]
            pts = [[dx, dy]]
            if p["bottom"]:
                pts.append([dx + p["bottom"], dy])
            if p["top"]:
                pts.append([dx + p["top"], top])
            pts.append([dx, top])
            region = "polygon([" + ",".join(map(vec, pts)) + "])"
        else:
            region = profile(p, dx, dy)
        turn = "" if angle == math.tau else f",angle:{num(math.degrees(angle))} deg"
        call = (
            f"{'cut' if cut else 'revolve'}({name},axis:y,at:{num(dx)}{turn}{options})"
        )
    else:
        raise Gap("primitive " + k)
    return f"sketch {name} on {plane} {{ section = {region} }}", call


def model(steps):
    lines = ["partdown 2", 'part "Benchmark" {']
    for i, (op, p) in enumerate(steps):
        if op == "finish":
            lines.append(f"  finish = {p}")
        else:
            sketch, call = sweep(p, f"plan{i}", op)
            lines.extend([f"  {sketch}", f"  body{i} = {call}"])
    return "\n".join(lines + ["}", ""])


def tools_for(op, p):
    # Subtracting a union is equivalent to subtracting each tool in turn.
    if p.get("op") == "union" and op in ("cut", "join"):
        return tools_for(op, p["a"]) + tools_for(op, p["b"])
    if p.get("op") == "intersection" and op == "intersection":
        return tools_for(op, p["a"]) + tools_for(op, p["b"])
    return [(op, p)]


def flatten(p):
    if p["kind"] != "boolean":
        return [("join", p)]
    op = {"union": "join", "difference": "cut", "intersection": "intersection"}[p["op"]]
    return flatten(p["a"]) + tools_for(op, p["b"])


def profile_blend(p, feature):
    """Vertical edges of a polygonal prism map to individual 2D corners."""
    k, f = p["kind"], p["frame"]
    radius = feature["size"]
    if radius <= 0 or feature["act"] not in ("fillet", "chamfer"):
        raise Gap("nonuniform or invalid blend")
    if k == "box":
        w, d, h = p["size"]
        vertices = [[0, 0], [w, 0], [w, d], [0, d]]
    elif (
        k == "extrude"
        and len(p["profile"]) == 1
        and all("line" in s for s in p["profile"][0])
    ):
        h = p["height"]
        vertices = [s["line"][0] for s in p["profile"][0]]
    else:
        raise Gap("nonpolygonal edge selection")
    selected = set()
    caps = []
    for point in feature["points"]:
        delta = [a - b for a, b in zip(point, f["origin"])]
        x, y, z = [sum(a * b for a, b in zip(delta, f[key])) for key in "xyz"]
        if abs(z) < 1e-8 or abs(z - h) < 1e-8:
            caps.append("body0.bottom" if abs(z) < 1e-8 else "body0.top")
            continue
        candidates = [i for i, v in enumerate(vertices) if math.dist([x, y], v) < 1e-8]
        if len(candidates) != 1 or not 0 < z < h:
            raise Gap("unresolved vertical edge")
        selected.add(candidates[0])
    if not selected:
        raise Gap("no vertical edges")
    if caps and (
        set(Counter(caps).values()) != {len(vertices)} or feature["act"] != "fillet"
    ):
        raise Gap("mixed edge subset")
    options = ""
    if feature["act"] == "fillet":
        options = ",corner:" + vec(
            [radius if i in selected else 0 for i in range(len(vertices))]
        )
    else:
        points = []
        for i, v in enumerate(vertices):
            if i not in selected:
                points.append(v)
                continue
            for w in [vertices[i - 1], vertices[(i + 1) % len(vertices)]]:
                d = math.dist(v, w)
                if d <= radius:
                    raise Gap("chamfer exceeds edge")
                points.append([a + (b - a) * radius / d for a, b in zip(v, w)])
        vertices = points
    shape = "polygon([" + ",".join(map(vec, vertices)) + "]" + options + ")"
    steps = [("join", dict(p, rounded_profile=shape))]
    if caps:
        steps.append(
            (
                "finish",
                f"fillet(edges({' + '.join(sorted(set(caps)))},body0.sides),{num(radius)})",
            )
        )
    return steps


def cap_feature(p, feature):
    k, action = p["kind"], feature["act"]
    if k not in ("box", "cylinder", "extrude") or action not in (
        "fillet",
        "chamfer",
        "shell",
    ):
        raise Gap("feature " + action + " on " + k)
    f = p["frame"]
    height = p["size"][2] if k == "box" else p["height"]
    caps = []
    for pt in feature["points"]:
        h = sum((a - b) * z for a, b, z in zip(pt, f["origin"], f["z"]))
        if abs(h) < 1e-8:
            caps.append("body0.bottom")
        elif abs(h - height) < 1e-8:
            caps.append("body0.top")
        else:
            raise Gap("non-cap selector")
    size = num(feature["size"])
    if action == "shell" and len(caps) == 1:
        return f"shell(open:{caps[0]},wall:{size})"
    if action not in ("fillet", "chamfer") or not caps:
        raise Gap("multiple openings")
    if k == "cylinder":
        edges = 1
    elif k == "box":
        edges = 4
    else:
        # Tangent segments can share a chain, so only handle one circular rim.
        if (
            len(p["profile"]) != 1
            or len(p["profile"][0]) != 1
            or "arc" not in p["profile"][0][0]
        ):
            raise Gap("profile edge selection")
        edges = 1
    if set(Counter(caps).values()) != {edges}:
        raise Gap("partial rim")
    return f"{action}(edges({' + '.join(sorted(set(caps)))},body0.sides),{size})"


def result(name, steps, v, a=None, scale=None, **extra):
    if v is not None and v <= 0:
        raise Gap("empty result")
    if scale is None:
        scale = (a, v)
    if v is not None and scale[0] is None:
        raise Gap("no error scale")
    return model(steps), dict(
        operation=name,
        volume=v,
        area=a,
        volume_limit=1e-6 * scale[0] + 1e-9 * scale[1] if v is not None else None,
        area_limit=1e-6 * a + 1e-9 + 1e-6 * a * a / v if a is not None else None,
        **extra,
    )


def similarity(p, m):
    # For a reflection flip the extrusion axis and exchange its two caps.
    def mapped(v):
        return [sum(a * b for a, b in zip(row, v)) for row in m]

    f = p["frame"]
    x, y, z = [mapped(f[k]) for k in "xyz"]
    scale = math.hypot(*x)
    if not scale or any(abs(math.hypot(*v) - scale) > 1e-9 * scale for v in (y, z)):
        raise Gap("nonuniform transform")
    det = sum(x[i] * (y[i - 2] * z[i - 1] - y[i - 1] * z[i - 2]) for i in range(3))
    if abs(abs(det) - scale**3) > 1e-9 * scale**3:
        raise Gap("nonorthogonal transform")
    o = [a + b[3] for a, b in zip(mapped(f["origin"]), m)]
    q = dict(p)
    k = p["kind"]
    if k == "extrude" and abs(scale - 1) > 1e-10:
        raise Gap("scaled profile")
    if det < 0 and k in ("box", "extrude"):
        h = p["size"][2] if k == "box" else p["height"]
        o = [a + h * b for a, b in zip(o, z)]
        z = [-a for a in z]
    for prop in ["height", "top", "bottom", "radius", "major", "minor"]:
        if prop in p:
            q[prop] = p[prop] * scale
    if k == "box":
        q["size"] = [a * scale for a in p["size"]]
    q["frame"] = {
        "origin": o,
        "x": [a / scale for a in x],
        "z": [a / scale for a in z],
        "y": [a / scale * (1 if det > 0 or k in ("box", "extrude") else -1) for a in y],
    }
    return q, scale


def booleans(c, gaps):
    a, b = c["a"], c["b"]
    if c["many"]:
        m = c["many"]
        steps = [("join", m["target"])] if m["target"] else []
        steps.extend(("cut" if m["target"] else "join", t) for t in m["tools"])
        yield result("sequential-many", steps, m["volume"], m["area"])
        return
    if c["mirror"]:
        m = c["mirror"]
        other, _ = similarity(a, m["matrix"])
        yield result(
            "reflected-union", [("join", a), ("join", other)], m["volume"], m["area"]
        )
        return
    iv, ia = c["iv"], c["ia"]
    if c["itself"]:
        iv, ia = a["volume"], a["area"]
    scale = (
        a.get("area", 0) + b.get("area", 0),
        a.get("volume", 0) + b.get("volume", 0),
    )
    for op, left, right in [
        ("union", a, b),
        ("intersection", a, b),
        ("a-b", a, b),
        ("b-a", b, a),
    ]:
        try:
            area = None
            bound = scale
            if iv is None:
                volume = None
            elif op == "intersection":
                volume, area = iv, ia
                if c["small"] and ia:
                    bound = (ia, iv)
            elif op == "union":
                if "volume" not in a or "volume" not in b:
                    volume = None
                else:
                    volume = scale[1] - iv
            else:
                if "volume" not in left:
                    volume = None
                else:
                    volume = left["volume"] - iv
                if volume is not None and abs(volume) < 1e-14 * left["volume"]:
                    raise Gap("zero or unresolved difference")
            extra = {}
            if volume is None:
                probes = [
                    [
                        p,
                        "In"
                        if {
                            "union": x or y,
                            "intersection": x and y,
                            "a-b": x and not y,
                            "b-a": y and not x,
                        }[op]
                        else "Out",
                    ]
                    for p, x, y in c["samples"]
                ]
                if {s for _, s in probes} != {"In", "Out"}:
                    raise Gap("insufficient inside/outside samples")
                extra["points"] = probes
            if (
                op == "intersection"
                and left["kind"] != "boolean"
                and right["kind"] == "boolean"
            ):
                left, right = right, left
            act = {"union": "join", "intersection": "intersection"}.get(op, "cut")
            yield result(
                op, flatten(left) + tools_for(act, right), volume, area, bound, **extra
            )
        except Gap as err:
            gaps.append(f"{op}: {err}")


def translate(c, gaps):
    cat = c["test"].split("/")[0]
    if cat == "step":
        raise Gap("STEP reader required")
    a, b, f = c["a"], c["b"], c["feature"]
    if c["sound"] or c["limit"]:
        raise Gap("multiple acceptable outcomes")
    if c["loft"]:
        raise Gap("loft sections")
    if c["refuse"]:
        if c["family"] in (
            "invalid-sizes",
            "dips-past-axis",
            "invalid-constructions",
            "self-crossing-curved-profiles",
        ):
            # A subtractive region can legally cross its stock. It cannot
            # express the source's invalid boundary between two loops.
            if len(a.get("profile", [])) > 1 or a["kind"] == "sphere":
                raise Gap("invalidity lost in translation")
            steps = flatten(a)
        elif c["family"] in (
            "shell-past-its-limit",
            "fillet-rim-past-the-radius",
            "fillet-plate-past-half-thickness",
            "invalid-blend-sizes",
        ):
            steps = flatten(a) + [("finish", cap_feature(a, f))]
        else:
            raise Gap("unmapped invalid input")
        yield model(steps), {"operation": "reject", "reject": True}
    elif c["family"] == "transforms":
        other, scale = similarity(a, c["matrix"])
        yield result(
            "transformed-construction",
            [("join", other)],
            a["volume"] * scale**3,
            a["area"] * scale**2,
        )
    elif c["chain"] is not None:
        steps = flatten(a)
        for act in c["chain"]:
            if act.get("act") in ("fillet", "chamfer") and steps == [("join", a)]:
                steps = profile_blend(a, act)
            elif "cut" in act:
                steps.extend(tools_for("cut", act["cut"]))
            elif "join" in act:
                steps.extend(tools_for("join", act["join"]))
            else:
                raise Gap("chain: " + act.get("act", "transform or exchange"))
        if c["volume"] is None:
            raise Gap("no chain volume")
        yield result(
            "profile-chain" if "rounded_profile" in steps[0][1] else "chain",
            steps,
            c["volume"],
            c["area"],
            (a["area"] + (c["area"] or a["area"]), a["volume"] + c["volume"]),
        )
    elif cat == "booleans" or (cat == "parts" and c["iv"] is not None):
        yield from booleans(c, gaps)
    elif cat == "constructions":
        yield result("construct", flatten(a), a["volume"], a["area"])
    elif cat == "queries" and (c["sides"] or c["bbox"]):
        if a["kind"] == "boolean" and not c["bbox"]:
            raise Gap("composite query")
        yield result(
            "classify" if c["sides"] else "bounds",
            flatten(a),
            a.get("volume"),
            a.get("area"),
            points=c["sides"],
            bbox=c["bbox"],
        )
    elif f:
        operation = f["act"]
        try:
            steps = flatten(a) + [("finish", cap_feature(a, f))]
        except Gap:
            if operation not in ("fillet", "chamfer"):
                raise
            steps = profile_blend(a, f)
            operation = "profile-" + operation
        v, s = b.get("volume", c["volume"]), b.get("area", c["area"])
        if not v:
            raise Gap("no feature volume")
        yield result(
            operation, steps, v, s, (a["area"] + (s or a["area"]), a["volume"] + v)
        )
    else:
        raise Gap(
            {"queries": "query API", "modify": "transformation"}.get(
                cat, "unmapped operation"
            )
        )


def nist(validation):
    # Upstream's case key uses FNV-1a of the relative filename, not the file bytes.
    for filename in sorted(json.loads(validation.read_text())):
        h = 0xCBF29CE484222325
        for byte in ("step-nist@1|" + filename).encode():
            h = ((h ^ byte) * 0x100000001B3) % (1 << 64)
        yield {
            "id": f"step-nist-{h:016x}",
            "family": "step-nist",
            "test": "step/read-nist",
        }


def generate(source, validation, out):
    out.mkdir()
    inventory, entries = {}, []
    with source.open() as lines:
        cases = list(map(json.loads, lines))
    cases.extend(nist(validation))
    for c in cases:
        key = c["id"]
        if key in inventory:
            raise ValueError("duplicate " + key)
        gaps, operations = [], []
        try:
            for text, entry in translate(c, gaps):
                op = entry["operation"]
                stem = f"{key}--{op}"
                if Path(stem).name != stem or op in operations:
                    raise ValueError(stem)
                (out / (stem + ".part")).write_text(text)
                entries.append(
                    dict(entry, stem=stem, id=key, test=c["test"], family=c["family"])
                )
                operations.append(op)
        except Gap as exc:
            gaps.append(str(exc))
        inventory[key] = {"test": c["test"], "operations": operations, "gaps": gaps}
    if len(inventory) != 5217:
        raise ValueError("expected 5,217 seed 1 cases")
    with (out / "coverage.tsv").open("w") as table:
        print("id", "category", "programs", "first_gap", sep="\t", file=table)
        for key, row in sorted(inventory.items()):
            print(
                key,
                row["test"].split("/")[0],
                ",".join(row["operations"]),
                next(iter(row["gaps"]), "-"),
                file=table,
                sep="\t",
            )
    (out / "inventory.json").write_text(json.dumps(inventory, indent=2) + "\n")
    (out / "manifest.json").write_text(
        json.dumps(
            {"suite": "3.1.1", "seed": 1, "generated": len(cases), "entries": entries}
        )
        + "\n"
    )
    print(
        len(entries),
        "programs from",
        sum(bool(r["operations"]) for r in inventory.values()),
        "IDs",
    )
    print(dict(Counter(e["operation"] for e in entries)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["source", "validation", "out"]:
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    generate(args.source, args.validation, args.out)
