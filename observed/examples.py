"""Match modelling stimuli to archived sources by exact content, never by score."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

from worker import Gap, rules, source
from run import inventory


def pair(op, a, b):
    return dict(op=op, a=a, b=b)


def apply(stock, feature):
    if "mirror_join" in feature:
        return pair(
            "union", stock, dict(op="transform", a=stock, matrix=feature["mirror_join"])
        )
    if "move" in feature:
        return dict(op="transform", a=stock, matrix=feature["move"])
    for name, op in [("cut", "difference"), ("join", "union")]:
        if name in feature:
            return pair(op, stock, feature[name])
    act = feature.get("act")
    if act in ("fillet", "chamfer", "shell"):
        return dict(op=act, a=stock, feature=feature)
    if act in ("offset", "offset_faces"):
        values = [feature["size"]]
    elif act == "draft":
        pull = feature["pull"]
        values = pull["origin"] + pull["direction"] + [feature["size"]]
    elif act == "move_faces":
        values = [v for row in feature["matrix"] for v in row]
    elif act == "chamfer_two":
        values = [feature["size"], *feature["radii"]]
    else:
        raise Gap("unmapped edit")
    return dict(
        op="direct", a=stock, action=act, points=feature["points"], values=values
    )


def models(case):
    if case["assembly"]:
        for i, shape in enumerate(case["assembly"]["shapes"]):
            yield f"component-{i}", shape
        return
    if case["many"]:
        yield "batch", case["many"]
        return
    if case["input"] or case["loft"]:
        return
    a = case["a"]
    yield "a", a
    if case["chain"] or case["feature"]:
        for i, step in enumerate(case["chain"] or [case["feature"]]):
            try:
                a = apply(a, step)
            except Gap:
                return
            yield f"edit-{i + 1}", a
    elif case["matrix"] or case["mirror"]:
        yield (
            "transform",
            dict(op="transform", a=a, matrix=case["matrix"] or case["mirror"]),
        )
    elif case["query"] and "split" in case["query"]:
        origin, normal = case["query"]["split"]
        for side, sign in [("positive", 1), ("negative", -1)]:
            yield (
                side,
                dict(op="half", a=a, origin=origin, normal=[sign * x for x in normal]),
            )
    elif case["b"]:
        b = case["b"]
        yield "b", b
        for op in ("intersection", "union", "difference"):
            yield op, pair(op, a, b)
            yield "reverse-" + op, pair(op, b, a)
    elif case["itself"]:
        for op in ("intersection", "union", "difference"):
            yield op, pair(op, a, a)


def index(requests, inputs, output):
    categories, skipped = inventory()
    selected = categories.keys() - skipped.keys()
    with requests.open() as f:
        items = [c for c in map(json.loads, f) if c["id"] in selected]
    if sorted(c["id"] for c in items) != sorted(selected):
        raise ValueError("unexpected stimulus selection")
    with output.open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "role", "source"])
        for case in sorted(items, key=lambda c: c["id"]):
            for role, model in models(case):
                try:
                    data = source(model).encode()
                except (Gap, rules.Gap):
                    continue
                path = inputs / (sha256(data).hexdigest() + ".part")
                if path.is_file() and path.read_bytes() == data:
                    w.writerow([case["id"], role, path.name])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["requests", "inputs", "output"]:
        p.add_argument(key, type=Path)
    index(**vars(p.parse_args()))
