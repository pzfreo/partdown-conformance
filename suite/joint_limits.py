"""Four-face edge witnesses and self-intersecting semicircular outlines."""
from math import dist, pi, tau
from rolling import WORLD


def applies(p):
    stock = p["a"] if p.get("op") in ("chamfer", "fillet") else p
    if stock.get("kind") not in ("extrude", "revolve") or len(stock.get("profile",[])) != 1:
        return False
    loop, = stock["profile"]
    if len(loop) == 8:
        return stock["kind"] == "extrude" and all("line" in e for e in loop) and (
            loop[2]["line"][0] == loop[6]["line"][0])
    return stock is p and [list(e) for e in loop] == [["line"], ["line"], ["arc"]]


def check(ok):
    if not ok:
        raise ValueError("unexpected contact or crossing profile")


def diagnostic(p):
    stock = p.get("a", p)
    loop, = stock["profile"]
    if len(loop) == 8:
        h = stock["height"]
        corners = [[0,0], [h,0], [h,h], [2*h,h], [2*h,2*h], [h,2*h], [h,h], [0,h], [0,0]]
        check(stock["frame"] == WORLD and h > 0)
        check(loop == [dict(line=corners[i:i+2]) for i in range(8)])
        if stock is p:
            return "Stock", None
        f = p["feature"]
        point, = f["points"]
        check(f["act"] == p["op"] and 0 < f["size"] < h/2)
        check(point[:2] == [h,h] and 0 < point[2] < h)
        return p["op"].title()+" joint", "kernel: edit: no edge at "+str(point)
    arc = loop[2]["arc"]
    x,y = arc["center"]
    r = arc["radius"]
    check(y == 0 and r > 0 and arc["start"] == 0 and arc["sweep"] == pi)
    start, peak = loop[0]["line"]
    other, end = loop[1]["line"]
    check(peak == other and dist(peak,[x+r/2,2*r]) < 1e-12)
    check(dist(start,[x-r,0]) < 1e-12 and dist(end,[x+r,0]) < 1e-12)
    if stock["kind"] == "revolve":
        check(stock["angle"] == tau and x > r)
    else:
        check(stock["height"] > 0)
    return "Crossing arc", None


def render(p):
    from worker import num, place
    from translate import vec
    stock = p.get("a",p)
    loop, = stock["profile"]
    lines = ['partdown 2', 'part "Boundary contact" {']
    if len(loop) == 8:
        s = stock["height"]
        for label, c in (("lower",s/2), ("upper",3*s/2)):
            lines.append(f'  sketch {label} on xy(0) {{ {label}Square = rect({num(s)},{num(s)},center:{vec([c,c])}) }}')
            lines.append(f'  {label}Block = extrude({label},{num(s)})')
        if stock is not p:
            f = p["feature"]
            lines.append(f'  edit = {p["op"]}(edges(near: {vec(f["points"][0])}),{num(f["size"])})')
    else:
        f = stock["frame"]
        rev = stock["kind"] == "revolve"
        frame = place(f["origin"], [-v for v in f["y"]] if rev else f["z"], f["x"])
        start, peak = loop[0]["line"]
        end = loop[1]["line"][1]
        arc = loop[2]["arc"]
        top = [arc["center"][0], arc["radius"]]
        path = f'path({vec(end)},arc({vec(start)},through:{vec(top)}),line({vec(peak)}))'
        lines.append(f'  sketch profile on {frame} {{ boundary = {path} }}')
        op = 'revolve(profile,axis:y,at:0)' if rev else f'extrude(profile,{num(stock["height"])})'
        lines.append('  solid = '+op)
    return '\n'.join([*lines, '}', ''])
