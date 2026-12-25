"""Form a pole at the first spline knot and use coaxial cutters above it."""

from pathlib import Path
from math import dist, tau
from families import projected
from families.followup import require
from families.imported import filename
from families.placements import attachment
from translate import place, num
from solids import local, shifted
from worker import Program, source

HERE = Path(__file__).resolve().parents[2] / "diagnostics/pole"


def stock(p):
    require(
        p["angle"] == tau
        and p["profile"]
        == [
            [
                {"conic": {"a": [0, 0], "apex": [4, 0], "b": [8, 8], "w": 1}},
                {"line": [[8, 8], [0, 8]]},
                {"line": [[0, 8], [0, 0]]},
            ]
        ]
    )
    f = p["frame"]
    plane = place(shifted(p, [0, 0, -0.5])["frame"]["origin"], f["z"], f["x"])
    text = (
        'partdown 2\npart "Pole" {\n  sketch base on '
        + plane
        + " { outline = circle(r:8) }\n  blank = extrude(base,8.5)\n"
    )
    tools = []
    for j in range(3):
        tool = (HERE / f"trim{j}.part").read_text()
        tools.append(tool)
        text += f'  use trim{j} = part("{filename(tool)}")\n  wall{j} = cut(import: trim{j}, origin: {attachment(f)})\n'
    return Program(text + "}\n", *tools)


def reverse(p):
    """Traverse an exact extrusion from its other cap in a right-handed basis."""
    top = shifted(p, [0, 0, p["height"]])
    f = top["frame"]
    spline = p["profile"][0][0]["spline"]
    controls = [[x, -y] for x, y in reversed(spline["ctrl"])]
    return dict(
        top,
        frame=dict(f, y=[-x for x in f["y"]], z=[-x for x in f["z"]]),
        profile=[[dict(spline=dict(spline, ctrl=controls))]],
    )


def render(req):
    op = req.get("op")
    if not op:
        if req.get("kind") == "revolve":
            return stock(req)
        if req.get("kind") == "box":
            return source(req)
        return projected.prism(reverse(req), True)
    a, b = req["a"], req["b"]
    if a["kind"] == "extrude":
        # Reverse both caps. Put the second operand first when symmetric.
        x, y = (a, b) if op == "difference" else (b, a)
        return projected.render(dict(op=op, a=reverse(x), b=reverse(y)), True)
    p, box = (a, b) if a["kind"] == "revolve" else (b, a)
    require(box["kind"] == "box" and box["size"][:2] == [18, 18])
    f = p["frame"]
    require(all(dist(f[k], box["frame"][k]) < 1e-11 for k in "xyz"))
    require(dist(local(p, box["frame"]["origin"]), [-9, -9, -1]) < 1e-10)
    h = box["size"][2] - 1
    require(0 < h < 0.1)
    body = stock(p)
    if op == "difference" and a is box:
        return projected.remove(source(box), body)
    if op == "intersection":
        z, depth = 10, 10 - h
    elif op == "difference":
        z, depth = h, 1 + h
    else:
        require(op == "union")
        z, depth = -1, 1 + h
    plane = place(shifted(p, [0, 0, z])["frame"]["origin"], f["z"], f["x"])
    edit = (
        f"extrude(window,{num(depth)})"
        if op == "union"
        else f"cut(window,depth:{num(depth)})"
    )
    text = (
        body[:-2]
        + f"  sketch window on {plane} {{ square = rect(18,18) }}\n  result = {edit}\n}}\n"
    )
    return Program(text, body.tool, *body.additional.values())


def audit(record, folder):
    from replay import lookup
    from worker import validate

    if record["case"].startswith("spline-prisms-"):
        return projected.audit(record, folder)
    assert record["case"].startswith("paraboloid-tips-") and lookup(folder)
    tools = {
        filename(s): s for s in ((HERE / f"trim{j}.part").read_text() for j in range(3))
    }
    files = set(tools)
    for name, source_text in tools.items():
        assert (folder / name).read_text() == source_text

    def pole(text):
        assert text.startswith('partdown 2\npart "Pole" {')
        assert "outline = circle(r:8)" in text and "blank = extrude(base,8.5)" in text
        for j, name in enumerate(tools):
            assert f'use trim{j} = part("{name}")' in text
            assert text.count(f"cut(import: trim{j}, origin: place(") == 1
        assert text.count("part(") == 3

    assert [s["op"] for s in record["steps"][:10]] == [
        "revolve",
        "box",
        "union",
        "intersection",
        "intersection",
        "difference",
        "difference",
        "revolve",
        "box",
        "intersection",
    ]
    for step in record["steps"]:
        entry = step["file"]
        files.add(entry)
        text = (folder / entry).read_text()
        if step["op"] == "box":
            validate(text)
        elif "use trimTool0" in text:
            assert step["op"] == "difference"
            tool = step["tool"]
            child = (folder / tool).read_text()
            assert filename(child) == tool and f'part("{tool}")' in text
            pole(child)
            files.add(tool)
        else:
            pole(text)
            assert [step["tool"], *step["additional_tools"]] == list(tools)
            if step["op"] != "revolve":
                assert "square = rect(18,18)" in text
                assert (
                    "extrude(window," if step["op"] == "union" else "cut(window,depth:"
                ) in text
    assert files == {f.name for f in folder.glob("*.part")}
