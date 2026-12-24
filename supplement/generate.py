"""Materialize additional Partdown requests without changing the frozen suite."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from live_build import program  # noqa: E402
from translate import Gap, nist, vec, sweep  # noqa: E402
from curves import solids, precision  # noqa: E402
from translate import num  # noqa: E402


def apply(a, step):
    if "cut" in step:
        return dict(op="difference", a=a, b=step["cut"])
    if "join" in step:
        return dict(op="union", a=a, b=step["join"])
    if "move" in step:
        return dict(op="transform", a=a, matrix=step["move"])
    op = step.get("act")
    if op in ("fillet", "chamfer", "shell"):
        return dict(op=op, a=a, feature=step)
    raise Gap(op or next(iter(step)))


def requests(c):
    group = c["test"].split("/")[0]
    if c["loft"]:
        return "operation", {"loft": dict(kind="through", **c["loft"])}, None
    if c["assembly"]:
        assembly = c["assembly"]
        shapes = assembly["shapes"]
        return (
            "query-input",
            {f"shape{i}": p for i, p in enumerate(shapes)},
            {"parts": assembly["parts"], "clearance": assembly["clearance"]},
        )
    a = c["a"]
    if c["chain"]:
        for step in c["chain"]:
            a = apply(a, step)
        return "operation", {"chain": a}, None
    if c["feature"]:
        f = c["feature"]
        return "operation", {f["act"]: apply(a, f)}, None
    if c["matrix"]:
        raise Gap("non-similarity transform")
    if c["moved"] and group != "queries":
        b = c["b"]
        left, right = c["moved"]
        return (
            "operation",
            {
                "a": a,
                "b": b,
                "union": dict(op="union", a=a, b=b),
                "intersection": dict(op="intersection", a=a, b=b),
                "reverse-intersection": dict(op="intersection", a=b, b=a),
                "difference": dict(op="difference", a=a, b=b),
                "reverse-difference": dict(op="difference", a=b, b=a),
                "moved-intersection": dict(op="intersection", a=left, b=right),
            },
            None,
        )
    if group in ("constructions", "parts"):
        return "operation", {"construct": a}, None
    if group == "queries" and c["query"]:
        q = c["query"]
        if q.get("op"):
            a = dict(op=q["op"], a=a, b=c["b"])
        inputs = {"a": a}
        if "distance" in q:
            inputs["b"] = c["b"]
        return "query-input", inputs, q
    raise Gap("unmapped " + group)


def edit_call(f):
    action = f.get("act")
    if "move" in f or "mirror_join" in f:
        action = "move" if "move" in f else "mirror_join"
        f = {"matrix": f[action], "points": []}
        if action == "mirror_join":
            action = "affine_join"
    if "matrix" in f:
        values = [x for row in f["matrix"] for x in row]
    elif action in ("delete_faces", "full_round"):
        values = []
    elif action in ("fillet_radii", "chamfer_distances"):
        values = f["radii"]
    elif action == "draft":
        values = f["pull"]["origin"] + f["pull"]["direction"] + [f["size"]]
    elif action in (
        "offset",
        "shell",
        "offset_faces",
        "thicken",
        "fillet_faces",
        "fillet_conic",
        "fillet_g2",
        "fillet_setback",
        "fillet_setback_g2",
        "fillet_variable",
        "chamfer_two",
    ):
        values = [f["size"], *f.get("radii", [])]
    else:
        raise Gap(action or next(iter(f)))
    points = ",".join(vec(p) for p in f["points"])
    return f"directEdit({action},at:[{points}],values:{vec(values)})"


def base(recipe):
    # A meridian reconstructed from three points loses the sign of a radius.
    # Sketch subtraction also allows an outside cutter, unlike a profile hole.
    if (recipe.get("kind") == "sphere" and recipe["radius"] <= 0) or (
        recipe.get("kind") in ("extrude", "revolve") and len(recipe["profile"]) > 1
    ):
        return (
            'partdown 2\npart "Control geometry" {\n  start = '
            + precision(recipe)
            + "\n}\n"
        )
    try:
        return program(recipe, point_edges=True)
    except Gap:
        if recipe.get("op") not in (None, "union", "difference", "intersection"):
            raise
        return solids(recipe)


def direct(c):
    ops = c["chain"] or ([c["feature"]] if c["feature"] else [])
    if c["matrix"]:
        ops = [{"act": "affine", "matrix": c["matrix"], "points": []}]
    if c["input"]:
        tol = "" if c["sew"] is None else ",sew:" + num(c["sew"])
        lines = [
            "partdown 2",
            'part "Exchange" {',
            f'  imported = readStep("{c["id"]}.step"{tol})',
        ]
    else:
        lines = base(c["a"]).splitlines()[:-1]
    for i, f in enumerate(ops):
        if "cut" in f or "join" in f:
            op = next(iter(f))
            try:
                sketch, call = sweep(f[op], f"tool{i}", op)
                lines.append("  " + sketch)
            except Gap:
                if op != "join":
                    raise
                call = precision(f[op])
        elif f.get("exchange"):
            call = "directEdit(exchange,at:[],values:[])"
        elif f.get("act") in ("fillet", "chamfer"):
            points = ",".join(vec(p) for p in f["points"])
            if not points:
                raise Gap("empty edge selection")
            call = f"{f['act']}(edges(at:[{points}]),{num(f['size'])})"
        else:
            call = edit_call(f)
        lines.append(f"  edit{i} = {call}")
    return "\n".join([*lines, "}", ""])


def materialize(c):
    if c["input"]:
        return "reader", {"input": direct(c)}, None
    try:
        kind, recipes, query = requests(c)
        texts = {role: base(recipe) for role, recipe in recipes.items()}
        return kind, texts, query
    except Gap:
        if (c.get("feature") or c.get("chain") or c.get("matrix")) and not (c["loft"]):
            return "operation", {"edit": direct(c)}, None
        raise


def generate(raw, out):
    with (ROOT / "coverage.tsv").open() as f:
        inventory = {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}
    with raw.open() as f:
        cases = list(map(json.loads, f))
    validation = ROOT / "upstream/nist/validation.json"
    for c, source in zip(
        nist(validation), sorted(json.loads(validation.read_text())), strict=True
    ):
        cases.append(
            dict(
                c,
                input=True,
                source=source,
                sew=None,
                chain=None,
                feature=None,
                matrix=None,
            )
        )
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)) or set(ids) != set(inventory):
        raise ValueError("expected every original ID once")
    out.mkdir()
    rows = []
    for c in sorted(cases, key=lambda c: c["id"]):
        key = c["id"]
        legacy = inventory[key]
        if legacy["programs"]:
            continue
        row = dict(
            id=key,
            category=legacy["category"],
            test=c["test"],
            kind="gap",
            reason="",
            files={},
            query=None,
        )
        try:
            kind, texts, query = materialize(c)
        except Gap as exc:
            row["reason"] = str(exc)
        else:
            if c["input"]:
                dep = Path("exchange", key + ".step")
                (out / "exchange").mkdir(exist_ok=True)
                payload = (
                    (validation.parent / c["source"]).read_bytes()
                    if c.get("source")
                    else c["input"].encode()
                )
                (out / dep).write_bytes(payload)
                row["dependency"] = {
                    dep.as_posix(): hashlib.sha256(payload).hexdigest()
                }
                row["source"] = c.get("source", "suite")
            row.update(
                kind="rejection"
                if c.get("refuse")
                else "validation"
                if c.get("flagged")
                else kind,
                query=query,
            )
            for role, text in texts.items():
                track = (
                    "exchange"
                    if c["input"]
                    else "precision"
                    if "precisionSweep(" in text
                    else "direct"
                    if "directEdit(" in text
                    else "point-edges"
                    if "edges(at:" in text
                    else "basic"
                )
                file = Path(track, f"{key}--{role}.part")
                if file.parent != Path(track):
                    raise ValueError(file)
                payload = text.encode()
                (out / track).mkdir(exist_ok=True)
                (out / file).write_bytes(payload)
                row["files"][file.as_posix()] = hashlib.sha256(payload).hexdigest()
        rows.append(row)
    (out / "index.json").write_text(json.dumps(rows, sort_keys=True, indent=2) + "\n")
    print(Counter(x["kind"] for x in rows))
    print(Counter(x["reason"] for x in rows if x["reason"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    generate(**vars(parser.parse_args()))
