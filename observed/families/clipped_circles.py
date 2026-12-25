"""Exact clipped disks for circular meridians whose carrier crosses the axis."""
from math import isclose
import re

from families import axial, separated
from families.contacts import append
from families.followup import require
from families.near_edges import NUMBER
from rounds import sweep
from translate import num, place
from worker import rules, source, validate


def disk(r, x, y=0):
    return f"ellipse({num(2*r)},{num(2*r)},center:[{num(x)},{num(y)}])"


def apple(center, r):
    require(0 < center < r)
    return disk(r, -center), "&", rules.rect(4*r, 4*r, -2*r, 0)


def rim(req):
    # Validate the cylinder, finite top flat and upper witness.
    separated.render(req)
    stock = req["a"]
    radius, height = stock["radius"], stock["height"]
    r = req["feature"]["size"]
    x, z = radius-r, height-r
    require(0 < x < radius and z > 0)
    f = stock["frame"]
    plane = place(f["origin"], [-v for v in f["y"]], f["x"])
    text = sweep(stock, rules.rect(radius, z, -radius/2, z/2), True)
    core = rules.rect(x, r, -x/2, z+r/2)
    quarter = disk(r, -x, z), "&", rules.rect(2*r, 2*r, -radius, height)
    for region in (core, quarter):
        text = append(text, plane, region, "revolve({plan},axis:y,at:0)")
    return text


def check(text):
    n = NUMBER
    for i in range(3):
        expr = (rf"    r{i}_0 = ellipse\(({n}),({n}),center:\[({n}),({n})\]\)\n"
                rf"    r{i}_1 = rect\(({n}),({n}),center:\[({n}),({n})\]\)\n"
                rf"    r{i}_2 = r{i}_0 & r{i}_1\n")
        match = re.search(expr, text)
        if match:
            w,h,x,y,u,v,a,b = map(float, match.groups())
            assert w == h > 0 and u == v and x < 0
            if i == 2:
                assert u == w and isclose(a+w/2, x, abs_tol=1e-12)
                assert y > 0 and isclose(b-w/2, y, abs_tol=1e-12)
            else:
                assert u == 2*w and -w/2 < x and a == -w and y == b == 0
            assert re.match(rf"  }}\n  body{i} = (?:cut|revolve)\(plan{i},axis:y,at:0", text[match.end():])
            text = text[:match.start()] + text[match.end():]
    validate(text)


def on_cut_plane(stock):
    # The box normal is local X. Place the complete turn's seam on
    # the dividing plane, so it cannot run through either open half.
    f = stock["frame"]
    return dict(stock, frame=dict(f, x=f["y"], y=[-v for v in f["x"]]))


def render(req):
    op = req.get("op")
    if req.get("action") == "offset":
        p = req["a"]
        require(p["kind"] == "torus")
        amount, = req["values"]
        text = sweep(p, apple(p["major"], p["minor"]+amount), True)
    elif op == "fillet":
        text = rim(req)
    elif req.get("kind") == "revolve":
        text = axial.spindle(on_cut_plane(req), region=apple)
    elif op in ("union", "intersection", "difference"):
        reverse = req["b"]["kind"] == "revolve"
        p, block = (req["b"], req["a"]) if reverse else (req["a"], req["b"])
        require(all(abs(x-y)<1e-8 for x,y in zip(p["frame"]["x"], block["frame"]["z"])))
        text = axial.spindle(on_cut_plane(p), block, op, reverse, region=apple)
    else:
        text = source(req)
    check(text)
    return text
