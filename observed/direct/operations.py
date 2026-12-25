"""Operation tests. Never replace a requested finish by its resulting profile."""
import os

from families.contacts import append
from families.followup import add_tool, require
from families.pivot import path
from solids import local, shifted
from translate import num, place, vec
from worker import Gap, rules, source


def plane(p):
    f = p["frame"]
    return place(f["origin"],f["z"],f["x"])


def stock(p):
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="boundaries":
        if p["kind"]=="cylinder":
            frame = p["frame"]
            support = place(frame["origin"],[-v for v in frame["y"]],frame["x"])
            r,h = p["radius"],p["height"]
            return append('partdown 2\npart "Drum" {\n}\n',support,
                          rules.rect(r,h,r/2,h/2),"revolve({plan},axis:y,at:0)")
        if p["kind"]=="extrude" and len(p["profile"])==1:
            from families.extensions import compact
            return compact(p)
    if p.get("kind")=="revolve" and any("conic" in e for e in p["profile"][0]):
        from families import cap_turns, oval_edges
        if len(p["profile"][0])==3:
            return cap_turns.cap(p,None)
        if os.getenv("PARTDOWN_DIRECT_BATCH")=="relief":
            # Shift the seam by a quarter turn about the unchanged axis.
            frame = p["frame"]
            p = dict(p,frame=dict(frame,x=frame["y"],y=[-x for x in frame["x"]]))
        return oval_edges.render(p)
    if p.get("kind")=="slab":
        from families.planar import base
        return base(p)[0]
    if p.get("kind")=="extrude":
        loops = p["profile"]
        if len(loops)==1 and sum("arc" in e for e in loops[0])==6 and len(loops[0])==12:
            from families.extensions import compact
            return compact(p)
        if len(loops)==1 and all("line" in edge for edge in loops[0]):
            vertices = [e["line"][0] for e in loops[0]]
            require([e["line"][1] for e in loops[0]]==vertices[1:]+vertices[:1])
            blank = 'partdown 2\npart "Prism" {\n}\n'
            if len(vertices)!=len(set(map(tuple,vertices))):
                # Split two touching loops at the common vertex. Retain
                # both prisms before the requested exterior edge edit.
                repeated = [i for i,v in enumerate(vertices) if vertices.count(v)>1]
                require(len(repeated)==2)
                i,j = repeated
                for loop in (vertices[:i]+vertices[j:],vertices[i:j]):
                    require(len(loop)>=3)
                    blank = append(blank,plane(p),path(*loop),"extrude({plan},"+num(p["height"])+")")
                return blank
            return append(blank,plane(p),path(*vertices),"extrude({plan},"+num(p["height"])+")")
    try:
        return source(p)
    except Gap:
        if p.get("kind") not in ("extrude","revolve"):
            raise
        from families.extensions import compact
        return compact(p)


def closed_round(p,t):
    """Shell a dome or rounded drum and seal its opening."""
    from math import dist, pi, tau
    blank = 'partdown 2\npart "Sealed case" {\n}\n'
    if p["kind"]=="sphere":
        r = p["radius"]
        require(0<t<r)
        # Leave a straight skirt for the opening, then trim at the equator.
        text = append(blank,plane(shifted(p,[0,0,-r])),rules.circle(r,0,0),
                      "extrude({plan},"+num(2*r)+")")
        text = text[:-2]+f"  dome = fillet(edges(body0.top,body0.sides),{num(r)})\n  cup = shell(open:body0.bottom,wall:{num(t)})\n}}\n"
        text = append(text,plane(p),rules.circle(2*r,0,0),"cut({plan},depth:"+num(2*r)+")")
        f = p["frame"]
        support = place(f["origin"],[-y for y in f["y"]],f["x"])
        u = r-t
        lid = path([r,0],[0,-r,3*r/5,-4*r/5],[0,-u],[u,0,3*u/5,-4*u/5])
        return append(text,support,lid,"revolve({plan},axis:y,at:0)")

    require(p["kind"]=="revolve" and p["angle"]==tau and len(p["profile"])==1)
    edges = p["profile"][0]
    require(len(edges)==6)
    first,last = [edges[i]["arc"] for i in (1,3)]
    a,r = first["center"]
    h = edges[4]["line"][0][1]
    R = a+r
    require(0<r<R and 0<t<R and 2*max(t,r)<h)
    require(first["radius"]==last["radius"]==r and first["start"]==-pi/2
            and last["start"]==0 and first["sweep"]==last["sweep"]==pi/2)
    require(dist(last["center"],[a,h-r])<1e-9)
    lines = [[[0,0],[a,0]],[[R,r],[R,h-r]],[[a,h],[0,h]],[[0,h],[0,0]]]
    for i,ends in zip((0,2,4,5),lines):
        require(all(dist(x,y)<1e-9 for x,y in zip(edges[i]["line"],ends)))
    cylinder = dict(kind="cylinder",radius=R,height=h,frame=p["frame"])
    if t>=r:
        # The inner rounds have disappeared. Round only the sealed exterior.
        text = shell(cylinder,dict(points=[],size=t))
        lo,hi = [shifted(p,[R,0,z])["frame"]["origin"] for z in (0,h)]
        return text[:-2]+f"  rims = fillet(edges(near: {vec(lo)}) + edges(near: {vec(hi)}),{num(r)})\n}}\n"
    text = stock(cylinder)[:-2]+f"  rims = fillet(edges(body0.top,body0.sides) + edges(body0.bottom,body0.sides),{num(r)})\n  cup = shell(open:body0.top,wall:{num(t)})\n}}\n"
    return append(text,plane(shifted(p,[0,0,h-t])),rules.circle(a,0,0),
                  "extrude({plan},"+num(t)+")")


def turned_shell(p,f):
    """Retain both named end faces of the blank through the rotary cut."""
    h,a,b,t = p["height"],p["bottom"],p["top"],f["size"]
    require(h>2*t>0 and a>b>=0)
    if not b and not f["points"]:
        # Open the truncated cone from below, then restore the bottom slice.
        smaller = shifted(p,[0,0,t])
        radius = a*(h-t)/h
        smaller.update(height=h-t,bottom=radius)
        text = turned_shell(smaller,dict(size=t,points=[smaller["frame"]["origin"]]))
        frame = p["frame"]
        support = place(frame["origin"],[-v for v in frame["y"]],frame["x"])
        base = path([0,0],[a,0],[radius,t],[0,t])
        return append(text,support,base,"revolve({plan},axis:y,at:0)")
    height = h if f["points"] else h-t
    cap = "top"
    if f["points"]:
        require(len(f["points"])==1)
        x,y,z = local(p,f["points"][0])
        cap = "top" if abs(z-h)<1e-8 else "bottom"
        require((cap=="top" or abs(z)<1e-8) and x*x+y*y<p[cap]**2)
    slope = (a-b)/h
    # Extend the cutter beyond both ends while staying off the axis.
    pad = min(h/4,b/(2*slope)) if b else h/4
    outer = 2*a
    frame = p["frame"]
    support = place(frame["origin"],[-v for v in frame["y"]],frame["x"])
    text = stock(dict(kind="cylinder",frame=frame,height=height,radius=outer))
    end = [[b-slope*pad,h+pad]] if b else [[0,h+pad],[0,h]]
    contour = path([a+slope*pad,-pad],[3*a,-pad],[3*a,h+pad],*end)
    text = append(text,support,contour,"cut({plan},axis:y,at:0)")
    text = text[:-2]+f"  cup = shell(open:body0.{cap},wall:{num(t)})\n}}\n"
    if not f["points"]:
        lid = path([0,height],[b+slope*t,height],[b,h],[0,h])
        text = append(text,support,lid,"revolve({plan},axis:y,at:0)")
    return text


def shelf(p,f):
    """Expose the opening as the surviving top of a transverse extrusion."""
    (q,) = f["points"]
    h = p["height"]
    x,y,z = local(p,q)
    edges, = p["profile"]
    require(len(edges)==6 and all("line" in e for e in edges))
    vertices = [e["line"][0] for e in edges]
    require([e["line"][1] for e in edges]==vertices[1:]+vertices[:1])
    w,b = vertices[2]
    a,c = vertices[4]
    d = vertices[3][0]
    require(vertices==[[0,0],[w,0],[w,b],[d,b],[a,c],[0,c]])
    require(0<d<x<w and abs(y-b)<1e-8 and 0<z<h and 0<b<c and a>0)
    frame = shifted(p,[0,0,h])["frame"]
    support = place(frame["origin"],frame["y"],frame["x"])
    base = append('partdown 2\npart "Open step" {\n}\n',support,
                  rules.rect(w,h,w/2,h/2),"extrude({plan},"+num(b)+")")
    arm = path([0,b],[d,b],[a,c],[0,c])
    text = append(base,plane(p),arm,"extrude({plan},"+num(h)+")")
    return text[:-2]+f"  cup = shell(open:body0.top,wall:{num(f['size'])})\n}}\n"


def shell(p,f):
    if p["kind"]=="cone" and os.getenv("PARTDOWN_DIRECT_TAPER")=="turned":
        return turned_shell(p,f)
    if not f["points"] and p["kind"] in ("sphere","revolve"):
        return closed_round(p,f["size"])
    kind = p["kind"]
    require(kind in ("box","cylinder","extrude","cone") and len(f["points"])<=2)
    t = f["size"]
    h = p["size"][2] if kind=="box" else p["height"]
    require(t>0)
    if kind=="cone":
        from math import atan2, degrees
        from families.contacts import AXES
        require(len(f["points"])==1 and h>0 and p["bottom"]>p["top"]>=0)
        x,y,z = local(p,f["points"][0])
        cap = "top" if abs(z-h)<1e-8 else "bottom"
        require((cap=="top" or abs(z)<1e-8) and x*x+y*y<p[cap]**2)
        # Radius at elevation z is bottom - z*tan(angle).
        angle = degrees(atan2(p["bottom"]-p["top"],h))
        support = "xy(0)" if p["frame"]==dict(AXES,origin=[0,0,0]) else plane(p)
        base = append('partdown 2\npart "Tapered cup" {\n}\n',support,
                      rules.circle(p["bottom"],0,0),
                      "extrude({plan},"+num(h)+",draft:"+num(angle)+" deg)")
    elif len(f["points"])==2:
        from solids import box_faces
        require(kind=="box")
        names = {(2,0):"bottom",(2,1):"top",(0,1):"right"}
        faces = box_faces(p,f["points"])
        require(len(faces)==2 and faces<=names.keys())
        if faces=={(0,1),(2,1)} and os.getenv("PARTDOWN_DIRECT_BATCH")=="boundaries":
            # Extend by two walls so the final right plane crosses the cavity.
            w,b,h = p["size"]
            text = stock(dict(p,size=[w+2*t,b,h]))[:-2]
            text += f"  cup = shell(open:body0.top,wall:{num(t)})\n}}\n"
            frame = shifted(p,[w,0,0])["frame"]
            support = place(frame["origin"],[-v for v in frame["x"]],frame["z"])
            return append(text,support,rules.rect(3*h,3*b,h/2,b/2),
                          "cut({plan},depth:"+num(3*t)+")")
        cap = " + body0.".join(names[i] for i in sorted(faces))
        base = stock(p)
    elif f["points"]:
        z = local(p,f["points"][0])[2]
        if min(abs(z),abs(z-h))>=1e-8:
            require(kind=="extrude")
            if os.getenv("PARTDOWN_DIRECT_SHELF")=="transverse":
                return shelf(p,f)
            face = "body0.near("+vec(f["points"][0])+")"
            return stock(p)[:-2]+f"  cup = shell(open:{face},wall:{num(t)})\n}}\n"
        cap = "top" if abs(z-h)<1e-8 else "bottom"
        base = stock(p)
    else:
        # Leave one wall thickness for the lid. The shell floor still
        # starts at the stock origin, so the sealed cavity spans [t,h-t].
        require(kind in ("box","cylinder") and h>2*t)
        cap = "top"
        if kind=="box":
            w,d,_ = p["size"]
            base = stock(dict(p,size=[w,d,h-t]))
            lid = rules.rect(w,d,w/2,d/2)
        else:
            base = stock(dict(p,height=h-t))
            lid = rules.circle(p["radius"],0,0)
    text = base[:-2]+f"  cup = shell(open:body0.{cap},wall:{num(t)})\n}}\n"
    if not f["points"]:
        text = append(text,plane(shifted(p,[0,0,h-t])),lid,"extrude({plan},"+num(t)+")")
    return text


def render(req):
    op = req.get("op")
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="complements":
        from direct.complements import cup, feet, spindle
        if req.get("action")=="fillet_radii" or (op=="difference" and req["a"].get("action")=="fillet_radii"):
            return feet(req)
        if req.get("action")=="offset":
            return spindle(req["a"],req["values"][0])
        if op=="shell":
            return cup(req,stock)
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="rotary022" and op=="direct":
        from direct.bevels import rotary
        return rotary(req)
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="bevels022" and op=="direct":
        from direct.bevels import render as bevels
        return bevels(req)
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="edges023":
        if req.get("action")=="offset_faces":
            from direct.closures import render as closures
            return closures(req,full=True)
        if req.get("kind")=="extrude":
            from families.extensions import compact
            return compact(req)
        from families.setback import render as junction
        return junction(req,direct="six")
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="junctions022" and op=="direct":
        p,points,radii = req["a"],req["points"],req["values"]
        if p.get("kind")=="box":
            from families.setback import render as junction
            return junction(req,direct=True)
        from families.feet import multiple
        multiple(req)  # Check post placement, single-edge setback and contacts.
        if req["action"]=="fillet_setback":
            require(len(points)==1)
            radii = radii[:1]
        text = render(p)[:-2]
        for j,(pt,r) in enumerate(zip(points,radii,strict=True)):
            text += f"  edge{j} = fillet(edges(near: {vec(pt)}),{num(r)})\n"
        return text+"}\n"
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="closures":
        if req.get("action")=="offset_faces":
            from direct.closures import render as closures
            return closures(req)
        from families.extensions import compact
        return compact(req)
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="supports" and req.get("action")=="offset_faces":
        from direct.supports import render as supports
        return supports(req)
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="reductions" and op=="direct":
        from direct.reductions import render as reduced
        return reduced(req,stock)
    if os.getenv("PARTDOWN_DIRECT_BATCH")=="components022":
        if req.get("kind")=="screw" or (op=="union" and req["b"].get("kind")=="screw"):
            from families.screws import render as threaded
            return threaded(req,hardware=True)
    relief = os.getenv("PARTDOWN_DIRECT_BATCH")=="relief"
    if relief and (op=="union" or (op=="difference" and req["b"].get("op")=="union")):
        # Use the drafted strips and conical corners only for the stock.
        from families.limits import cavity
        return cavity(req) if op=="union" else cavity(req["b"],source(req["a"]))
    if op=="intersection":
        item = req
        while item.get("op")=="intersection":
            require(item["b"].get("kind")=="box")
            item = item["a"]
        require(item.get("kind")=="box")
        return source(req)
    if op=="transform" and req["a"].get("kind")=="box":
        return source(req)
    if op=="union" and req["a"].get("kind")=="box" and req["b"].get("op")=="transform":
        require(req["b"]["a"].get("kind")=="box")
        return source(req)
    if op=="difference" and req["b"].get("op")=="intersection":
        from families.uprights import leaning
        return leaning(req)
    if op=="difference" and req["b"].get("kind")=="sphere":
        # A semicircle with its diameter on the rotation axis sweeps the ball.
        ball = req["b"]
        r = ball["radius"]
        require(r>0)
        return append(render(req["a"]),plane(ball),path([0,-r],[0,r,r,0]),
                      "cut({plan},axis:y,at:0)")
    if op in ("union","difference"):
        return add_tool(render(req["a"]),req["b"],op=="difference")
    if req.get("action")=="draft":
        return draft(req["a"],req["points"],req["values"])
    if req.get("action")=="offset":
        d, = req["values"]
        p = req["a"]
        if p.get("action")=="offset":
            # Minkowski addition is associative. Keep both actual sketch calls.
            first, = p["values"]
            require(first>0 and d>0 and p["a"]["kind"] in ("sphere","box"))
            base = offset(p["a"],first+d)
            return base.replace("parallel = offset(outline,"+num(first+d)+")",
                                "initial = offset(outline,"+num(first)+")\n"
                                "    parallel = offset(initial,"+num(d)+")")
        if p.get("op")=="difference":
            p = bore_profile(p["a"],p["b"])
        return offset(p,d)
    if not op:
        return stock(req)
    if op in ("fillet","chamfer","shell"):
        f = req["feature"]
        if relief and op in ("fillet","chamfer") and f["size"]==0:
            from families.stars import render as zero_stock
            zero_stock(req)  # Check the box edge and the zero-size preconditions.
            require(op==f["act"])
        else:
            require(op==f["act"] and f["size"]>0)
        if op=="shell":
            p = req["a"]
            if p.get("op")=="fillet":
                require(p["a"]["kind"] in ("box","extrude") and len(f["points"])==1)
                cap = local(p["a"],f["points"][0])[2]
                h = p["a"]["height"] if p["a"]["kind"]=="extrude" else p["a"]["size"][2]
                require(abs(cap-h)<1e-8)
                return render(p)[:-2]+f"  cup = shell(open:body0.top,wall:{num(f['size'])})\n}}\n"
            return shell(p,f)
        require(f["points"])
        edges = " + ".join("edges(near: "+vec(pt)+")" for pt in f["points"])
        text = render(req["a"])
        name = "second" if "  finish = " in text else "finish"
        if "  second = " in text:
            count = text.count(" = fillet(")+text.count(" = chamfer(")
            name = f"finish{count+1}"
        return text[:-2]+f"  {name} = {op}({edges},{num(f['size'])})\n}}\n"
    raise Gap("no direct command for this request")


def sharp_root(edges,d):
    """Recover the sharp meridian only when the whole root arc disappears."""
    from math import cos, dist, pi, sin
    require(len(edges)==7 and all("line" in edges[i] for i in (0,1,2,4,5,6)))
    arc = edges[3]["arc"]
    cx,cz = arc["center"]
    r = arc["radius"]
    a,b = edges[2]["line"]
    c,e = edges[4]["line"]
    theta = arc["start"]+arc["sweep"]
    require(d>=r>0 and abs(arc["start"]+pi/2)<1e-10 and -pi/2<=arc["sweep"]<0)
    require(dist(b,[cx,cz-r])<1e-9 and a[0]>b[0] and a[1]==b[1])
    require(dist(c,[cx+r*cos(theta),cz+r*sin(theta)])<1e-9)
    dx,dz = e[0]-c[0],e[1]-c[1]
    require(dz>0 and abs(dx*cos(theta)+dz*sin(theta))<1e-9)
    corner = [c[0]+dx*(a[1]-c[1])/dz,a[1]]
    require(0<corner[0]<b[0] and e[0]>0)
    return path(edges[0]["line"][0],edges[1]["line"][0],a,corner,e,edges[5]["line"][1])


def offset(p,d):
    """Use a true planar parallel in the meridian or the transverse sketch."""
    require(d>0)
    k = p["kind"]
    f = p["frame"]
    if k=="extrude" and len(p["profile"])==2:
        return drilled(p,d)
    if k in ("box","extrude"):
        if k=="box":
            w,b,h = p["size"]
            region = rules.rect(w,b,w/2,b/2)
        else:
            h = p["height"]
            require(len(p["profile"])==1)
            edges = p["profile"][0]
            require(all("line" in e for e in edges))
            vertices = [e["line"][0] for e in edges]
            require([e["line"][1] for e in edges]==vertices[1:]+vertices[:1])
            convex = all((b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])>=-1e-10
                         for a,b in zip(vertices,vertices[1:]+vertices[:1]) for v in vertices)
            if not convex:
                # One re-entrant right angle. Neither arm disappears.
                w,b = vertices[2]
                a,l = vertices[4]
                require(vertices==[[0,0],[w,0],[w,b],[a,b],[a,l],[0,l]])
                require(0<d<min(w-a,l-b))
            region = path(*vertices)
        support = plane(shifted(p,[0,0,-d]))
        end = [f"  block = extrude(plan,{num(h+2*d)})",
               f"  upper = fillet(edges(block.top,block.sides),{num(d)})",
               f"  lower = fillet(edges(block.bottom,block.sides),{num(d)})"]
        trim = []
    else:
        support = place(f["origin"],[-y for y in f["y"]],f["x"])
        side = -1 if k=="torus" and os.getenv("PARTDOWN_DIRECT_BATCH")=="meridians" else 1
        if k=="sphere":
            span = p["radius"]
            region = rules.circle(span,0,0)
        elif k=="torus":
            span = p["major"]+p["minor"]
            region = rules.circle(p["minor"],side*p["major"],0)
        elif k=="revolve":
            from math import hypot, tau
            from translate import loop
            require(p["angle"]==tau and len(p["profile"])==1)
            edges = p["profile"][0]
            # In the retained half-plane the original radial section
            # always has a nearest point at least as close as its mirror.
            require(edges[-1]["line"][0][0]==edges[-1]["line"][1][0]==0)
            span = max(hypot(*v) if "line" in e else
                       hypot(*e["arc"]["center"])+e["arc"]["radius"]
                       for e in edges for v in e.get("line",[None]))
            if (os.getenv("PARTDOWN_DIRECT_ROOTS")=="sharp" and len(edges)==7
                    and "arc" in edges[3] and d>=edges[3]["arc"]["radius"]):
                region = sharp_root(edges,d)
            else:
                region = loop(edges)
        elif k=="cylinder":
            h,r = p["height"],p["radius"]
            span = h+r
            region = rules.rect(2*r,h,0,h/2)
        else:
            require(k=="cone")
            a,b,h = p["bottom"],p["top"],p["height"]
            span = a+b+h
            low = [[-a,0],[a,0]] if a else [[0,0]]
            high = [[b,h],[-b,h]] if b else [[0,h]]
            region = path(*low,*high)
        extent = span+d+1
        trim = ["    window = "+rules.rect(extent,2*extent,side*extent/2,0),
                "    meridian = parallel & window"]
        end = ["  result = revolve(plan,axis:y,at:0)"]
    return "\n".join(['partdown 2','part "Parallel body" {',
                      f"  sketch plan on {support} {{","    outline = "+region,
                      f"    parallel = offset(outline,{num(d)})",*trim,"  }",*end,"}",""])


def draft(p,points,values):
    """Extrude with draft on chosen sides, trimming excess on the others."""
    from math import degrees, tan
    from families import imported
    from families.contacts import AXES
    from solids import box_faces, draft_planes
    from worker import Program

    # Validate the pull, neutral plane, angle and all supplied side witnesses.
    require(list(draft_planes(p,points,values)))
    faces = sorted(box_faces(p,points))
    w,b,h = p["size"]
    t = tan(values[6])
    angle = num(degrees(values[6]))
    closing = [size/(t*n) for i,size in enumerate((w,b))
               if (n:=sum(j==i for j,_ in faces))]
    height = min(h,1.25*min(closing))
    margin = 2*height*t+1
    low = [0 if (i,0) in faces else -margin for i in range(2)]
    high = [size if (i,1) in faces else size+margin for i,size in enumerate((w,b))]
    if p["frame"]==dict(AXES,origin=[0,0,0]) and all(y-x>2*height*t for x,y in zip(low,high)):
        sizes = [y-x for x,y in zip(low,high)]
        center = [(x+y)/2 for x,y in zip(low,high)]
        region = rules.rect(*sizes,*center)
        text = append('partdown 2\npart "Drawn block" {\n}\n',"xy(0)",region,
                      "extrude({plan},"+num(height)+",draft:"+angle+" deg)")
        if len(faces)<4:
            text = append(text,"xy(0)",rules.rect(w,b,w/2,b/2),"cut({plan},outside:true)")
        return text

    # Opposing faces can meet before the extrusion ends. Trim the stock
    # with a reversed drafted prism per witness instead of extruding
    # through a zero-width section. Each tool has one active boundary.
    z0 = h+1
    xmax = z0*t
    reach = (h+2)*t+w+b+2
    region = rules.rect(reach+xmax,2*reach,(xmax-reach)/2,0)
    tool = append('partdown 2\npart "Draw tool" {\n}\n',"xy(0)",region,
                  "extrude({plan},"+num(h+2)+",draft:"+angle+" deg)")
    text = stock(p)[:-2]+'  use wedge = part("'+imported.filename(tool)+'")\n'
    for j,(axis,side) in enumerate(faces):
        o = [0,0,z0]
        o[axis] = side*p["size"][axis]
        f = shifted(p,o)["frame"]
        x = [(1-2*side)*v for v in f["xy"[axis]]]
        z = [-v for v in f["z"]]
        q = dict(frame=dict(origin=f["origin"],x=x,y=rules.cross(z,x),z=z))
        inv = place(local(q,[0,0,0]),[q["frame"][k][2] for k in "xyz"],
                    [q["frame"][k][0] for k in "xyz"])
        text += f"  side{j} = cut(import: wedge, origin: {inv})\n"
    return Program(text+"}\n",tool)

def drilled(p,d):
    """At radius u inside the bore the axial extension is sqrt(d²-(r-u)²)."""
    from math import acos, cos, pi, sin, sqrt, tau
    outer,(inner,) = p["profile"]
    arc = inner["arc"]
    x,y = arc["center"]
    r,h = arc["radius"],p["height"]
    w,b = outer[2]["line"][0]
    require(abs(arc["sweep"])==tau and 0<r<min(x,w-x,y,b-y) and d!=r)
    require([e["line"][0] for e in outer]==[[0,0],[w,0],[w,b],[0,b]])
    base = offset(dict(p,profile=[outer]),d)
    f = shifted(p,[x,y,0])["frame"]
    support = place(f["origin"],[-q for q in f["y"]],f["x"])
    angle = (acos(min(1,r/d))+pi/2)/2
    u,v = r-d*cos(angle),d*sin(angle)
    op = "cut({plan},axis:y,at:0)"
    if d<r:
        hole = path([0,-d-1],[r,-d-1],[r,-d],[r-d,0,u,-v],
                    [r-d,h],[r,h+d,u,h+v],[r,h+d+1],[0,h+d+1])
        return append(base,support,hole,op)
    limit = sqrt(d*d-r*r)
    for z,sign in ((0,-1),(h,1)):
        far = z+sign*(d+1)
        cup = path([0,far],[r,far],[r,z+sign*d],[0,z+sign*limit,u,z+sign*v])
        base = append(base,support,cup,op)
    return base

def bore_profile(plate,pin):
    from math import tau
    require(plate["kind"]=="box" and pin["kind"]=="cylinder")
    require(pin["frame"]["z"]==plate["frame"]["z"])
    w,b,h = plate["size"]
    x,y,z = local(plate,pin["frame"]["origin"])
    require(z<0 and z+pin["height"]>h)
    vertices = [[0,0],[w,0],[w,b],[0,b]]
    outer = [dict(line=[a,c]) for a,c in zip(vertices,vertices[1:]+vertices[:1])]
    bore = dict(arc=dict(center=[x,y],radius=pin["radius"],start=0,sweep=-tau))
    return dict(kind="extrude",profile=[outer,[bore]],height=h,frame=plate["frame"])
