"""Construct positive-rise screws with the publicly observed helical cut."""
from math import cos, dist, floor, sin, tau
import re

from families.contacts import AXES, append
from families.followup import add_tool, require
from families.pivot import path
from families.separated import clip
from rounds import sweep
from translate import num
from worker import append_cut, rules, source, validate

FRAME = "  frame spindle = place(origin:[0,0,0],z:[0,0,1],x:[1,0,0])"
REVERSE = "  frame descending = place(origin:[0,0,0],z:[0,0,-1],x:[1,0,0])"
NUMBER = r"([0-9]+(?:\.[0-9]+)?)"
CUT = re.compile(r"  body(\d+) = cut\(plan\1,along:helix\(pitch:" + NUMBER +
                 ",turns:" + NUMBER + r",about:(spindle|descending)\)\)")


def validate_screw(text):
    # Only the witnessed, positive-pitch named-frame cut is added to the
    # existing vocabulary. All sketches and other operations go through it.
    lines = []
    seen = cuts = 0
    descending = False
    for line in text.splitlines():
        if line == FRAME:
            seen += 1
        elif line == REVERSE:
            assert not descending
            descending = True
        elif m := CUT.fullmatch(line):
            assert m[4]=="spindle" or descending
            assert seen == 1 and float(m[2]) > 0 and float(m[3]) > 0
            assert any(s.startswith(f"  sketch plan{m[1]} on xz(0) {{") for s in lines)
            # The general sketch validator requires a following action.
            # Check only its sketch grammar here. CUT checks the actual action.
            lines.append(f"  body{m[1]} = cut(plan{m[1]},depth:1)")
            cuts += 1
        else:
            lines.append(line)
    assert seen == int(cuts > 0)
    validate("\n".join(lines)+"\n")


def screw(p, other=None, op=None, reverse=False):
    require(p["frame"] == dict(AXES, origin=[0,0,0]))
    edges, = p["profile"]
    pitch = tau*p["rise"]
    turns = p["angle"]/tau
    require(turns > 0.5 and turns != 1)
    if len(edges) == 1:
        arc = edges[0]["arc"]
        x,y = arc["center"]
        r = arc["radius"]
        require(arc["sweep"]==tau and x>r>0 and pitch>2*r)
        u,v = x-r,x+r
        lo,hi = y-r,y+r
        positive = rules.circle(r,x,y)
        gap = path([u,y],[v,y,x,hi],[v,y+pitch],[u,y+pitch,x,lo+pitch])
        below = lambda z: path([u,y+z],[v,y+z,x,lo+z],[v,y+z-2*pitch],[u,y+z-2*pitch])
        above = lambda z: path([u,y+z],[v,y+z,x,hi+z],[v,y+z+2*pitch],[u,y+z+2*pitch])
    elif len(edges) == 4 and len({e["line"][0][1] for e in edges}) > 2:
        from families.envelopes import polygon
        # Thread flanks are affine in radius. Subtract the trapezoid
        # between the upper flank and the next turn's lower flank.
        points = [e["line"][0] for e in edges]
        require([e["line"][1] for e in edges] == points[1:]+points[:1])
        (u,a),(u1,b),(v,c),(v1,d) = sorted(points)
        require(0 < u == u1 < v == v1 and 0 < b-a < pitch and 0 < d-c < pitch)
        ordered = [[u,a],[v,c],[v,d],[u,b]]
        require(points in [ordered[i:]+ordered[:i] for i in range(4)])
        lo,hi = min(a,c),max(b,d)
        positive = polygon([u,a],[v,c],[v,d],[u,b])
        gap = polygon([u,b],[v,d],[v,c+pitch],[u,a+pitch])
        below = lambda z: polygon([u,a+z],[v,c+z],[v,lo+z-2*pitch],[u,lo+z-2*pitch])
        above = lambda z: polygon([u,b+z],[v,d+z],[v,hi+z+2*pitch],[u,hi+z+2*pitch])
    else:
        require(len(edges)==4)
        (u,lo),(v,_),(_,hi),_ = [e["line"][0] for e in edges]
        pts = [[u,lo],[v,lo],[v,hi],[u,hi]]
        require(0<u<v and 0<hi-lo<pitch and
                [e["line"] for e in edges]==[[pts[i-1],pts[i]] for i in (1,2,3,0)])
        def slab(a,b,extra=0.5):
            return rules.rect(v-u+2*extra,b-a,(u+v)/2,(a+b)/2)
        positive = slab(lo,hi,0)
        gap = slab(hi,lo+pitch)
        below = lambda z: slab(lo+z-2*pitch,lo+z)
        above = lambda z: slab(hi+z,hi+z+2*pitch)

    def remove(text,region,length,descending=False):
        if FRAME not in text:
            text = text[:-2]+FRAME+"\n}\n"
        if descending and REVERSE not in text:
            text = text[:-2]+REVERSE+"\n}\n"
        axis = "descending" if descending else "spindle"
        return append(text,"xz(0)",region,"cut({plan},along:helix(pitch:"+num(pitch)+
                      ",turns:"+num(length)+",about:"+axis+"))")

    if reverse and op=="difference":
        return remove(fastener(other) if other.get("kind")=="revolve" else source(other),positive,turns)
    top = hi+pitch*turns
    blank = dict(height=top-lo,frame=dict(AXES,origin=[0,0,lo]))
    text = sweep(blank,(rules.circle(v,0,0),"-",rules.circle(u,0,0)))
    if turns < 1:
        require(other is None)
        R = 2*(v+abs(lo)+abs(top)+1)
        x,y = R*cos(p["angle"]),R*sin(p["angle"])
        front = rules.arc([-R,0],[R,0],[0,R])
        back = rules.arc([-x,-y],[x,y],[y,-x])
        outside = (rules.rect(3*R,3*R,0,0),"-",(front,"+",back))
        text = append_cut(text,"xy(0)",outside,2*R,-R)
        text = remove(text,below(0),turns)
        return remove(text,above(0),turns)
    if len(edges)==1 and turns>=2:
        # Across a full pitch the two extremal radii of the circular gap
        # would touch the next coil. Divide at the mid-height plane.
        mid = y+pitch/2
        lower = path([u,y],[v,y,x,hi],[v,mid],[u,mid])
        upper = path([u,mid],[v,mid],[v,y+pitch],[u,y+pitch,x,lo+pitch])
        text = remove(text,lower,turns-1)
        text = remove(text,upper,turns-1)
    else:
        text = remove(text,gap,turns-1)
    # At a fixed azimuth the first turn starts at z=pitch*azimuth/tau.
    # The last ends one turn lower after crossing the terminal angle.
    # Start both directions on XZ, reversing rotation and rise together.
    n = floor(turns)
    fraction = turns-n
    text = remove(text,below(0),0.5)
    text = remove(text,below(pitch),0.5,True)
    if fraction:
        text = remove(text,above(n*pitch),fraction)
        text = remove(text,above(n*pitch),1-fraction,True)
    else:
        text = remove(text,above((n-1)*pitch),0.5)
        text = remove(text,above(n*pitch),0.5,True)
    if other is None:
        return text
    if op=="intersection":
        reach = 2*(top+v+dist([0,0,0],other["frame"]["origin"])+1)
        return clip(text,other,reach)
    return add_tool(text,other,op=="difference")


def stock_region(p):
    from families.envelopes import polygon
    from translate import loop
    outer, *holes = p["profile"]
    if all("line" in e for e in outer):
        region = polygon(*(e["line"][0] for e in outer))
    else:
        require("line" in outer[-1])
        region = loop(outer[:-1])
    for h in holes:
        require(len(h) == 1 and abs(h[0]["arc"]["sweep"]) == tau)
        region = (region,"-",loop(h))
    return region


def rod_chamfer(stock,feature):
    from families.envelopes import polygon
    require(stock.get("op") == stock["a"].get("op") == "union")
    core,base = stock["a"]["a"],stock["a"]["b"]
    ridge = stock["b"]
    require(core["kind"] == base["kind"] == "cylinder" and ridge["kind"]=="screw")
    require(core["frame"] == base["frame"] == ridge["frame"] == dict(AXES,origin=[0,0,0]))
    r,h,d = core["radius"],core["height"],feature["size"]
    (x,y,z), = feature["points"]
    require(abs(dist([x,y],[0,0])-r)<1e-8 and z==h and 0<d<r)
    top = max(e["line"][0][1] for e in ridge["profile"][0])+ridge["rise"]*ridge["angle"]
    require(max(top,base["height"])<h-d)
    section = polygon([r-d,h],[r,h-d],[r,h])
    return append(fastener(stock),"xz(0)",section,"cut({plan},axis:y,at:0)")


def cut_ridge(core,ridge):
    # A minus (thread intersect slab) restores A above and below the slab.
    thread,slab = ridge["a"],ridge["b"]
    require(thread["kind"]=="screw" and slab["kind"]=="cylinder")
    lo = slab["frame"]["origin"][2]
    hi = lo+slab["height"]
    require(slab["frame"]==dict(AXES,origin=[0,0,lo]))
    require(core["frame"]==dict(AXES,origin=[0,0,0]) and core["angle"]==tau)
    outer, = core["profile"]
    r = max(e["line"][0][0] for e in outer)
    h = max(e["line"][0][1] for e in outer)
    require(r < slab["radius"] and 0 < lo < hi < h)
    text = screw(thread,core,"difference",True)
    for z,w in ((0,lo),(hi,h-hi)):
        clip_region = rules.rect(2*r+2,w,0,z+w/2)
        region = (stock_region(core),"&",clip_region)
        text = append(text,"xz(0)",region,"revolve({plan},axis:y,at:0)")
    return text


def fastener(req):
    kind = req.get("kind")
    op = req.get("op")
    if kind == "screw":
        return screw(req)
    if kind in ("revolve","extrude"):
        require(req.get("angle",tau)==tau)
        return sweep(req,stock_region(req),kind=="revolve")
    if kind:
        return source(req)
    if op == "chamfer":
        return rod_chamfer(req["a"],req["feature"])
    left,right = req["a"],req["b"]
    if op == "union" and right.get("kind") == "screw":
        return add_stock(screw(right),left)
    if left.get("kind") == "revolve" and right.get("op") == "intersection":
        if op=="difference":
            return cut_ridge(left,right)
        if op=="intersection":
            left,right = right,left
    if op == "intersection" and left.get("kind")=="screw":
        return screw(left,right,op)
    if op == "union" and right.get("op")=="intersection":
        # Build the trimmed ridge first. Restoring the stock last also
        # restores any material that overlaps the radial thread base.
        return add_stock(fastener(right),left)
    text = fastener(left)
    if op == "intersection":
        require(right["kind"]=="revolve" and right["angle"]==tau and
                right["frame"]==dict(AXES,origin=[0,0,0]))
        return append(text,"xz(0)",stock_region(right),"cut({plan},axis:y,at:0,outside:true)")
    require(op in ("union","difference"))
    return add_stock(text,right,op=="difference")


def add_stock(text,p,cut=False):
    from worker import place
    if p.get("op")=="union" and not cut:
        return add_stock(add_stock(text,p["a"]),p["b"])
    if p.get("op")=="difference" and not cut:
        # Hex head top chamfer is wholly below the added shank.
        require(p["b"]["kind"]=="revolve")
        return add_stock(add_stock(text,p["a"]),p["b"],True)
    if p.get("kind") in ("box","cylinder"):
        return add_tool(text,p,cut)
    f = p["frame"]
    if p["kind"]=="revolve":
        require(p["angle"]==tau and f==dict(AXES,origin=[0,0,0]))
        action = "cut" if cut else "revolve"
        return append(text,"xz(0)",stock_region(p),action+"({plan},axis:y,at:0)")
    if p["kind"]=="cone":
        from families.envelopes import polygon
        require(cut and p["top"]==0 and f==dict(AXES,origin=f["origin"]))
        tool = polygon([0,0],[p["bottom"],0],[0,p["height"]])
        plane = place(f["origin"],[0,-1,0],f["x"])
        return append(text,plane,tool,"cut({plan},axis:y,at:0)")
    require(p["kind"]=="extrude")
    plane = place(f["origin"],f["z"],f["x"])
    if cut:
        return append_cut(text,plane,stock_region(p),p["height"],-p["height"])
    return append(text,plane,stock_region(p),"extrude({plan},"+num(p["height"])+")")


def render(req, hardware=False):
    if hardware:
        text = fastener(req)
        validate_screw(text)
        return text
    op = req.get("op")
    if req.get("kind")=="screw":
        text = screw(req)
    elif op in ("union","intersection","difference") and req["a"].get("kind")=="screw":
        text = screw(req["a"],req["b"],op)
    elif op in ("union","intersection","difference") and req["b"].get("kind")=="screw":
        text = screw(req["b"],req["a"],op,True)
    else:
        text = source(req)
    validate_screw(text)
    return text
