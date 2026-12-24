"""Translate only live modelling requests into the audited Partdown subset."""

import math
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "evidence/tools")]
from rounds import rims, bevel  # noqa: E402
from solids import box_walls, draft_planes, edit, hollow  # noqa: E402
import rewrite as rules  # noqa: E402
from split import validate, contact_guard  # noqa: E402
from live_build import steps, build  # noqa: E402
from translate import Gap, model, place, profile, num  # noqa: E402


def stock_radius(stock, origin):
    """Conservative distance to every point, using only input dimensions."""
    if stock.get("kind") not in {"box", "cone", "cylinder", "sphere", "torus"}:
        raise Gap("need a primitive stock bound")
    reach = sum(stock.get("size", [])) + sum(
        stock.get(k, 0) for k in ("height", "bottom", "top", "radius", "minor", "major")
    )
    return 2 * (1 + math.dist(stock["frame"]["origin"], origin) + reach)


def append_cut(text, support, region, depth, start=None):
    # R030a, R031a, R069 and R070. Cut inward from an explicit frame.
    n = text.count("  sketch ")
    lines = rules.sketch(n, "xy", 0, region)
    lines[0] = lines[0].replace("xy(0)", support)
    offset = "" if start is None else f"from:{num(start)},"
    lines.append(f"  body{n} = cut(plan{n},{offset}depth:{num(depth)})")
    return "\n".join(text.splitlines()[:-1] + lines + ["}", ""])


def half(text, stock, o, direction):
    r = stock_radius(stock, o)

    def unit(v):
        h = math.hypot(*v)
        if not h:
            raise Gap("zero normal")
        return [x / h for x in v]

    z = unit(direction)
    index = min(range(3), key=lambda i: abs(z[i]))
    x = unit(rules.cross(z, [float(i == index) for i in range(3)]))
    return append_cut(text, place(o, z, x), rules.rect(2 * r, 2 * r, 0, 0), r)


def intersect_profile(stock, tool):
    # First clip both ends, then cut out the complement of the footprint.
    # R034 and R053 preserve grouping, including holes.
    f = tool["frame"]
    support = place(f["origin"], f["z"], f["x"])
    radius = stock_radius(stock, f["origin"])
    h = tool["height"]
    outer = rules.rect(2 * radius, 2 * radius, 0, 0)
    shape = rules.profile(profile(tool), lambda a, b: (a, b))
    text = append_cut(source(stock), support, outer, radius)
    text = append_cut(text, support, outer, radius, -(h + radius))
    return append_cut(text, support, rules.combine(outer, "-", shape), h, -h)


def lower(request):
    if request.get("op") in ("fillet", "chamfer"):
        stock = request["a"]
        if stock.get("kind") in ("cylinder", "cone"):
            return rims(stock, [request["feature"]])
        if stock.get("op") in ("fillet", "chamfer") and stock["a"].get("kind") in (
            "cylinder",
            "cone",
        ):
            return rims(stock["a"], [stock["feature"], request["feature"]])
    if request.get("op") == "transform" and request["a"].get("op") == "transform":
        from translate import similarity

        base = request["a"]["a"]
        if "op" in base:
            raise Gap("transform of composite")
        moved, _ = similarity(base, request["a"]["matrix"])
        return source(dict(request, a=moved))
    if request.get("op") == "half":
        return half(
            source(request["a"]), request["a"], request["origin"], request["normal"]
        )
    if request.get("op") == "direct":
        if request["action"] == "chamfer_two":
            return bevel(request["a"], request["points"], request["values"])
        if request["action"] == "draft":
            stock = request["a"]
            text = source(stock)
            for o, d in draft_planes(stock, request["points"], request["values"]):
                text = half(text, stock, o, d)
            return text
        return source(edit(request))
    if request.get("op") == "shell":
        stock = request["a"]
        if stock.get("kind") in {"cone", "cylinder", "box", "sphere"}:
            f = request["feature"]
            cavity = hollow(stock, f["points"], f["size"])
            return source(dict(op="difference", a=stock, b=cavity))
    if request.get("op") == "difference" and request["b"].get("op") == "difference":
        b = request["b"]
        history = request["a"]
        for wall in box_walls(b["a"], b["b"]):
            history = dict(op="difference", a=history, b=wall)
        return translate_history(history)
    if request.get("op") == "intersection":
        a, b = request["a"], request["b"]
        if b.get("op") == "difference":
            # A intersect (B minus C) = (A intersect B) minus C.
            request = dict(
                op="difference", a=dict(op="intersection", a=a, b=b["a"]), b=b["b"]
            )
        elif b.get("kind") == "extrude" and a.get("kind") in {
            "box",
            "cylinder",
            "sphere",
            "torus",
            "cone",
        }:
            return intersect_profile(a, b)
    return translate_history(request)


def source(request):
    if not __debug__:
        raise RuntimeError("evidence validation requires assertions")
    try:
        result = lower(request)
        validate(result)
    except AssertionError as exc:
        raise Gap("outside audited syntax") from exc
    return result


def translate_history(request):
    # Use sweep parameters as an intermediate form. Never compile this draft.
    if request.get("op") not in (
        None,
        "union",
        "difference",
        "intersection",
        "many",
        "fillet",
        "chamfer",
        "shell",
        "transform",
    ):
        raise Gap("no audited translation for operation")
    node = request
    while node.get("op") in (
        "union",
        "intersection",
        "difference",
        "many",
    ) and node.get("a"):
        node = node["a"]
        if node.get("op") in ("direct", "half"):
            raise Gap("Boolean following a reconstructed edit")
    history = steps(request)
    if any(action == "finish" for action, _ in history[:-1]):
        raise Gap("further edits after finish")
    if any("op" in tool for action, tool in history if action != "finish"):
        raise Gap("composite operand")
    draft = model(history)
    if "angle:" not in draft and history[-1][0] != "finish":
        try:
            # Separate sweeps retain both operands, including empty cuts.
            return rules.placed(draft)
        except rules.Gap:
            pass
    result = rules.rewrite(draft)
    contact_guard(draft)
    return result


def run(request, cli, root, index):
    if request.get("reset"):
        for path in root.glob("*.step"):
            path.unlink()
        return True
    try:
        text = source(request)
    except (Gap, rules.Gap) as exc:
        return {"unsupported": str(exc)}
    archive = os.environ.get("PARTDOWN_OBSERVED_SOURCES")
    if archive:
        data = text.encode()
        dest = Path(archive) / (hashlib.sha256(data).hexdigest() + ".part")
        if not dest.exists():
            dest.write_bytes(data)

    def diagnostic(message):
        if request.get("op") in ("intersection", "difference", "half"):
            last = text.splitlines()[-2].strip().split(" = ", 1)
            if (
                len(last) == 2
                and last[1].startswith("cut(")
                and message == f"kernel: {last[0]}: boolean removed all material"
            ):
                return {"empty": True}
        return None

    answer = build(request, cli, root, source=text, diagnostic=diagnostic)
    if "path" in answer:
        dest = root / f"{index}.step"
        Path(answer["path"]).rename(dest)
        answer["path"] = str(dest)
    return answer


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        for i, line in enumerate(sys.stdin):
            try:
                answer = run(json.loads(line), sys.argv[1], Path(directory), i)
            except Exception as exc:
                answer = {"error": repr(exc)}
            print(json.dumps(answer), flush=True)
