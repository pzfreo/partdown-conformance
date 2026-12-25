"""Round 82. Use placed transverse sweeps and recheck solid classification."""
from families import analytic_edges, axial, elliptic_teeth, helical, placed_twist, trimmed
from worker import validate


def render(req):
    base = req
    while "a" in base:
        base = base["a"]
    p = req["b"] if req.get("b",{}).get("kind")=="sweep_path" else base
    if p.get("kind")=="sweep_path":
        if len(p["profile"][0])>1:
            return helical.render(req)
        return placed_twist.render(req)
    if base.get("kind")=="torus":
        # Rotate the offset torus meridian by two 45 degree steps.
        return analytic_edges.render(trimmed.diagonal(trimmed.diagonal(req)))
    if any("conic" in e for r in base.get("profile",[]) for e in r):
        return elliptic_teeth.render(req)
    if req.get("op")=="intersection":
        a,b = req["a"],req["b"]
        plate,pin = (a,b) if a["kind"]=="extrude" else (b,a)
        text = axial.intersection(plate,pin)
        validate(text)
        return text
    return trimmed.render(req)


def check(text,tool=None):
    if "along:helix" in text:
        assert tool is None
        if "turns:64," in text:
            return placed_twist.check(text)
        return helical.check(text)
    if any(token in text for token in ("  gap0 = ","outside:true"," = spin(")):
        return elliptic_teeth.check(text,tool)
    assert tool is None
    trimmed.check(text)
