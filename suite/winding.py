"""Opt-in B18 probes preserving the number of turns and contour traversal."""
from math import cos, pi, sin, tau

import folds
import plane_limits


def diagnostic(p):
    if folds.family(p)=="Dip":
        folds.check(p["angle"]==tau)
        return "Meridian",folds.diagnostic(p)[1]
    if plane_limits.applies(p) and p.get("kind")=="extrude":
        plane_limits.diagnostic(p)
        return "Diagonal",None
    loop, = p["profile"]
    arc,closing = loop
    a = arc["arc"]
    x,y = a["center"]
    r = a["radius"]
    folds.check(a["start"]==0 and a["sweep"]==5*pi/2 and r>0 and y==0)
    folds.check(closing["line"]==[[x,r],[x+r,0]])
    folds.check((p["kind"]=="revolve" and x>r and p["angle"]==tau)
                or (p["kind"]=="extrude" and p["height"]>0))
    # No generic unsupported operation qualifies as a diagnosed crossing.
    return "Overturn",None


def render(p):
    from worker import num,place
    from translate import vec
    group,_ = diagnostic(p)
    path, = p["profile"]
    if group=="Meridian":
        if len(path)==4:
            return folds.render(p)
        # Retain the left half of the ellipse and join at its diameter.
        w,h = path[1]["line"][1]
        r = -path[3]["conic"]["b"][0]
        return ('partdown 2\npart "Meridian" {\n  sketch profile on xz(0) {\n'
                f'    oval = ellipse({num(2*r)},{num(2*h)},center:[0,0])\n'
                f'    window = rect({num(4*r)},{num(4*h)},center:{vec([-2*r,0])})\n'
                '    left = oval & window\n'
                f'    base = rect({num(w)},{num(2*h)},center:{vec([w/2,0])})\n'
                '    outline = left + base\n  }\n  solid = revolve(profile,axis:y,at:0)\n}\n')
    f = p["frame"]
    rev = p["kind"]=="revolve"
    plane = place(f["origin"],[-v for v in f["y"]] if rev else f["z"],f["x"])
    if group=="Diagonal":
        nodes = [vec(edge["line"][0]) for edge in path]
        commands = [nodes[0]]+[f"line({q})" for q in nodes[1:]]
    else:
        a = path[0]["arc"]
        x,_ = a["center"]
        r = a["radius"]
        def at(k):
            angle = k*a["sweep"]/6
            return vec([x+r*cos(angle),r*sin(angle)]) if k<6 else vec([x,r])
        commands = [at(0)]+[f"arc({at(k)},through:{at(k-1)})" for k in (2,4,6)]
    op = "revolve(profile,axis:y,at:0)" if rev else f'extrude(profile,{num(p["height"])})'
    return ('partdown 2\npart "Winding" {\n'
            f'  sketch profile on {plane} {{ contour = path({",".join(commands)}) }}\n'
            f'  solid = {op}\n}}\n')
