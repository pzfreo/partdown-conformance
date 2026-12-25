"""Retest helical and geared stock and machine a periodic cubic cam."""

from families import helical, elliptic_teeth, placed_twist, projected, projected_edges
from families.followup import add_tool
from worker import Program, source


def render(req):
    a = req
    while a.get("a"):
        a = a["a"]
    b = req.get("b", {})
    if a.get("kind") == "sweep_path" or b.get("kind") == "sweep_path":
        sweep = a if a.get("kind") == "sweep_path" else b
        if len(sweep["profile"][0]) == 1:
            return placed_twist.render(req, single=True)
        return helical.render(req)
    if any("conic" in e for loop in a.get("profile", []) for e in loop):
        return elliptic_teeth.render(req)
    if a.get("kind") == "box" or req.get("op") in ("intersection", "fillet", "chamfer"):
        return projected_edges.render(req)
    if a.get("kind") == "extrude" and "spline" in a["profile"][0][0]:
        if req.get("op") in ("union", "difference"):
            stock = render(req["a"])
            text = add_tool(stock, b, req["op"] == "difference")
            return Program(text, stock.tool, *stock.additional.values())
        return projected.prism(req, True)
    return source(req)


def audit(record, folder):
    from families import imported
    from replay import lookup
    from worker import validate

    assert lookup(folder)
    name = record["case"]
    if name.startswith("part-machined-plate-cam-"):
        stock, cylinder, union, bore, cut = record["steps"]
        assert [s["op"] for s in record["steps"]] == [
            "extrude",
            "cylinder",
            "union",
            "extrude",
            "difference",
        ]
        for step in (cylinder, bore):
            validate((folder / step["file"]).read_text())
        texts = [(folder / s["file"]).read_text() for s in (stock, union, cut)]
        for a, b in zip(texts, texts[1:]):
            assert b.startswith(a[:-2])
        assert texts[0].count("cut(import: side") == 16
        assert texts[1].count("body1 = extrude(plan1,") == 1
        assert texts[2].count("body2 = cut(plan2,from:") == 1
        assert "r2_0 = path(" in texts[2] and "arc(" in texts[2]
        assert set(p.name for p in folder.glob("*.part")) == (
            {s["file"] for s in record["steps"]}
            | {stock["tool"], *stock["additional_tools"]}
        )
        for tool in (stock["tool"], *stock["additional_tools"]):
            text = (folder / tool).read_text()
            assert imported.filename(text) == tool and text.count("spline([") == 2
            assert text.count(" = loft([base,cap])") == 1
        return
    if name.startswith("sweeps-twisted-"):

        def single(text, tool):
            assert tool is None
            placed_twist.check(text, True, True)

        return imported.audit(record, folder, single)
    if name.startswith("part-gear-helical-"):
        return imported.audit(record, folder, helical.check)
    if name.startswith("part-gears-meshing-"):
        return imported.audit(record, folder, elliptic_teeth.check)
    assert "-spline-walls-at-a-sharp-corner-" in name
    return projected.audit(record, folder)
