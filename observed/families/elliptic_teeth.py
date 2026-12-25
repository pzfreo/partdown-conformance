"""Recover the elliptic segments of a repeated involute approximation."""
from math import atan2, cos, dist, hypot, sin, sqrt, tau
import re

from families import imported, quadratic
from families.contacts import AXES, append
from families.followup import add_tool, require
from families.near_edges import NUMBER
from rounds import sweep
from translate import loop, num, place
from worker import Program, rules, source, validate


def plus(a,b,t=1):
    return [x+t*y for x,y in zip(a,b)]


def scale(a,t):
    return [x*t for x in a]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def hull(edge):
    # Bound each edge of the chordal blank by a segment or a tangent triangle.
    if "line" in edge:
        return edge["line"]
    if "conic" in edge:
        c = edge["conic"]
        return [c["a"],c["b"]]
    arc = edge["arc"]
    a,s = arc["start"],arc["sweep"]
    require(abs(s)<tau/2)
    return [plus(arc["center"],(cos(t),sin(t)),arc["radius"]/w)
            for t,w in [(a,1),(a+s,1),(a+s/2,cos(s/2))]]


def separated(p,q,margin=-1e-12):
    for polygon in (p,q):
        for a,b in zip(polygon,polygon[1:]+polygon[:1]):
            n = [a[1]-b[1],b[0]-a[0]]
            low,high = zip(*[(min(dot(v,n) for v in ring),max(dot(v,n) for v in ring))
                             for ring in (p,q)])
            if min(high)<=max(low)-margin*hypot(*n):
                return True
    return False


def bounds(vertices):
    xs,ys = zip(*vertices)
    return min(xs),max(xs),min(ys),max(ys)


def check_strip(strip,boundary,index):
    # Its open interior starts on the inner side of the chord. Keep the
    # other edges out so the overlapping stock never leaves the blank.
    a,b,c,d = bounds(strip)
    for j,(vertices,(lo,hi,bottom,top)) in enumerate(boundary):
        if j!=index and a<hi and b>lo and c<top and d>bottom:
            require(separated(strip,vertices),"elliptic segment extends beyond tooth")


def cap(c,inside,boundary,index,z=0):
    a,b = c["a"],c["b"]
    if inside:
        a,b = b,a
    w = c["w"]
    require(0<w<1)
    m = scale(plus(a,b),.5)
    v = plus(c["apex"],m,-1)
    o = plus(m,v,-w*w/(1-w*w))
    u = scale(v,w/(1-w*w))
    v = scale(plus(b,m,-1),1/sqrt(1-w*w))
    # Diagonalize uu^T + vv^T, orient the major axis from a to b.
    angle = .5*atan2(2*(u[0]*u[1]+v[0]*v[1]),u[0]**2+v[0]**2-u[1]**2-v[1]**2)
    x = [cos(angle),sin(angle)]
    if dot(plus(b,a,-1),x)<0:
        x = scale(x,-1)
    y = [-x[1],x[0]]
    rx,ry = [hypot(dot(u,n),dot(v,n)) for n in (x,y)]
    lo,hi = [dot(plus(p,o,-1),x) for p in (a,b)]
    top = max(dot(plus(p,o,-1),y) for p in (a,b))
    require(-rx<lo<hi<rx and top<0 and ry>0)
    # Only the lower graph is in the window. Leave overlap behind the chord.
    top *= .99
    back = [plus(plus(o,x,t),y,top) for t in (hi,lo)]
    check_strip([a,b,*back],boundary,index)
    bottom = -2*ry
    window = rules.rect(hi-lo,top-bottom,(lo+hi)/2,(bottom+top)/2)
    ellipse = f"ellipse({num(2*rx)},{num(2*ry)},center:[0,0])"
    return place([*o,z],[0,0,1],[*x,0]),(ellipse,"&",window)


def pattern(edges,inside):
    # The full circular arc at the tip of each tooth fixes the period.
    radii = [e["arc"]["radius"] for e in edges if "arc" in e]
    count = radii.count(max(radii))
    require(count>1 and len(edges)%count==0)
    period = len(edges)//count
    centre = next(e["arc"]["center"] for e in edges if "arc" in e and e["arc"]["radius"]==max(radii))
    for i,e in enumerate(edges):
        if "conic" not in e:
            continue
        c = e["conic"]
        ref = edges[i%period]["conic"]
        require(abs(c["w"]-ref["w"])<1e-10)
        t = tau*(i//period)/count
        if inside:
            t = -t
        for k in ("a","apex","b"):
            x,y = plus(ref[k],centre,-1)
            require(dist(plus(c[k],centre,-1),[x*cos(t)-y*sin(t),y*cos(t)+x*sin(t)])<1e-10)
    return count,period


def space_profile(p):
    edges = p["profile"][-1]
    inside = len(p["profile"])==2
    count,period = pattern(edges,inside)
    require(count>1)
    o = [0,0] if inside else centre(p)
    arcs = [e["arc"] for e in edges if "arc" in e and e["arc"]["center"]==o]
    radius = (min if inside else max)(a["radius"] for a in arcs)
    start = next(i for i,e in enumerate(edges) if "arc" in e and e["arc"]["radius"]==radius)
    arc = edges[start]["arc"]
    span = (edges+edges)[start+1:start+period]
    def at(t):
        return plus(o,[radius*cos(t),radius*sin(t)])
    first = at(arc["start"]+arc["sweep"])
    last = at(edges[(start+period)%len(edges)]["arc"]["start"])
    s = .9 if inside else 1.1
    require(inside or s*cos(tau/(2*count))>1)
    steps = [dict(line=[e["conic"]["a"],e["conic"]["b"]]) if "conic" in e else e for e in span]
    end = plus(o,plus(last,o,-1),s)
    begin = plus(o,plus(first,o,-1),s)
    steps += [dict(line=[last,end]),dict(line=[end,begin])]
    return edges,inside,count,o,radius,start,span,steps


def spaced(p):
    from solids import local
    edges,inside,count,o,radius,start,span,steps = space_profile(p)
    # The local cutter is used at successive integer pitches.
    canonical = dict(AXES,origin=[0,0,0])
    stock = p if o==[0,0] and p["frame"]==canonical else dict(p,frame=canonical)
    tool = sweep(stock,loop(steps))
    boundary = [(pts,bounds(pts)) for pts in map(hull,edges)]
    h = num(p["height"])
    for j,e in enumerate(span):
        if "conic" not in e:
            continue
        plane,region = cap(e["conic"],inside,boundary,(start+1+j)%len(edges))
        action = "extrude({plan},"+h+")" if inside else "cut({plan},from:-"+h+",depth:"+h+")"
        tool = append(tool,plane,region,action)
    blank = rules.circle(radius,*o)
    if inside:
        blank = (loop(p["profile"][0]),"-",blank)
    text = sweep(p,blank)[:-2]+'  use cutter = part("'+imported.filename(tool)+'")\n'
    for j in range(count):
        t = -tau*j/count
        f = p["frame"]
        if o==[0,0] and f==dict(AXES,origin=[0,0,0]):
            frame = place([0,0,0],[0,0,1],[cos(t),sin(t),0])
        else:
            def rot(x,y,z):
                return [x*cos(t)-y*sin(t),x*sin(t)+y*cos(t),z]
            c = [*o,0]
            q = plus(c,rot(*plus(local(p,[0,0,0]),c,-1)))
            frame = place(q,rot(*(f[k][2] for k in "xyz")),rot(*(f[k][0] for k in "xyz")))
        text += f"  gap{j} = cut(import: cutter, origin: {frame})\n"
    return Program(text+"}\n",tool)


def gear(p):
    if p["frame"]!=dict(AXES,origin=[0,0,0]) or centre(p)!=[0,0]:
        return spaced(p)
    outer,*holes = p["profile"]
    inside = bool(holes)
    edges = holes[0] if inside else outer
    count,period = pattern(edges,inside)
    if count>30:
        return spaced(p)
    base = [dict(line=[e["conic"]["a"],e["conic"]["b"]]) if "conic" in e else e for e in edges]
    i = next(i for i,e in enumerate(base) if "line" in e)
    chord = loop(base[i+1:]+base[:i])
    text = sweep(p,chord)
    h = num(p["height"])
    action = "extrude({plan},"+h+")"
    boundary = [(pts,bounds(pts)) for pts in map(hull,edges)]
    for index,edge in enumerate(edges[:period]):
        if "conic" not in edge:
            continue
        plane,region = cap(edge["conic"],inside,boundary,index)
        i = text.count("  sketch ")
        text = append(text,plane,region,action)
        if count>1:
            text = text[:-2]+f"  ring{i} = spin(body{i}, count: {count}, about: z)\n}}\n"
    if inside:
        return Program(imported.attach(sweep(p,loop(outer)),p,text),text)
    return text


def basic(text):
    for i,j,n in re.findall(r"  ring(\d+) = spin\(body(\d+), count: (\d+), about: z\)",text):
        assert i==j and int(n)>1 and f"  body{i} = " in text
    text = re.sub(r"  ring\d+ = spin\(body\d+, count: \d+, about: z\)\n","",text)
    oval = rf"ellipse\(({NUMBER}),({NUMBER}),center:\[0,0\]\)"
    for u,v in re.findall(oval,text):
        assert float(u)>=float(v)>0
    validate(re.sub(oval,"circle(r:1,center:[0,0])",text))


def tip(p):
    (curve,top,axis), = p["profile"]
    c = curve["conic"]
    r,h = c["b"]
    require(p["angle"]==tau and r>0 and h>0 and c["w"]==1)
    require(c["a"]==[0,0] and c["apex"]==[r/2,0])
    require(top["line"]==[[r,h],[0,h]] and axis["line"]==[[0,h],[0,0]])
    arc = quadratic.path([([-r,h],[0,-h],[r,h])])
    window = rules.rect(2*r,4*h,r,0)
    return sweep(p,(arc,"&",window),True)


def check(text,tool=None):
    if "  gap0 = " in text:
        basic(tool)
        decl = '  use cutter = part("'+imported.filename(tool)+'")\n'
        assert text.count(decl)==1
        def slot(m):
            rules.frame(m[1])
            return ""
        basic(re.sub(r"  gap\d+ = cut\(import: cutter, origin: (place\(.*\))\)\n",slot,text.replace(decl,"")))
    elif "outside:true" in text:
        assert tool is None and text.endswith("  body1 = cut(plan1,outside:true)\n}\n")
        validate(text.replace("cut(plan1,outside:true)","extrude(plan1,1)"))
    elif "spline(" in text:
        assert tool is None
        quadratic.check(text)
    else:
        imported.check(text,tool,basic)


def centre(p):
    return max((e["arc"] for e in p["profile"][0] if "arc" in e),
               key=lambda a:a["radius"])["center"]


def cover(p):
    # Fan each edge hull to the gear centre. Subdivide the root arcs so
    # their tangent intersections stay inside the available backlash.
    edges, = p["profile"]
    o = centre(p)
    pieces = []
    for e in edges:
        if "arc" in e:
            arc = e["arc"]
            s = arc["sweep"]/8
            for j in range(8):
                a,b,c = hull(dict(arc=dict(arc,start=arc["start"]+s*j,sweep=s)))
                pieces.append([o,a,c,b])
        elif "conic" in e:
            c = e["conic"]
            pieces.append([o,c["a"],c["apex"],c["b"]])
        else:
            pieces.append([o,*e["line"]])
    return [(vertices,bounds(vertices)) for vertices in pieces]


def disjoint(a,b):
    require(a["frame"]==b["frame"] and a["height"]==b["height"])
    right = cover(b)
    for p,(left,end,low,high) in cover(a):
        for q,(u,v,x,y) in right:
            if end<u or v<left or high<x or y<low:
                continue
            require(separated(p,q,margin=1e-8),"tooth envelopes touch")


def envelope(p):
    # Tangent edges enclose each rational convex flank.
    path = []
    for e in p["profile"][0]:
        if "conic" in e:
            c = e["conic"]
            path.extend([dict(line=[c["a"],c["apex"]]),dict(line=[c["apex"],c["b"]])])
        else:
            path.append(e)
    i = next(i for i,e in enumerate(path) if "line" in e)
    return loop(path[i+1:]+path[:i])


def pair(p):
    a,b,op = p["a"],p["b"],p["op"]
    disjoint(a,b)
    if op=="union":
        require(centre(a)==[0,0] and centre(b)!=[0,0])
        wheel = spaced(b)
        pinion = gear(a)
        # Offset all plan, body and profile identifiers of the second block.
        rest = "\n".join(pinion.splitlines()[2:])+"\n"
        rest = re.sub(r"\b(plan|body|r|ring)(\d+)",lambda m:m[1]+str(int(m[2])+1),rest)
        return Program(wheel[:-2]+rest,wheel.tool)
    if op=="difference":
        # The exact left operand is unchanged since even the outer covers miss.
        return gear(a)
    require(op=="intersection")
    # A and B lie in disjoint envelopes. Compute the empty intersection of
    # those envelopes in their supplied common plane, including moved pairs.
    f = b["frame"]
    plane = place(f["origin"],f["z"],f["x"])
    return append(sweep(a,envelope(a)),plane,envelope(b),"cut({plan},outside:true)")


def build(p):
    if p.get("op") in ("union","difference","intersection") and all(
            any("conic" in e for r in p[k].get("profile",[]) for e in r) for k in ("a","b")):
        return pair(p)
    if p.get("kind")=="revolve":
        return tip(p)
    if p.get("kind")=="extrude" and any("conic" in e for ring in p["profile"] for e in ring):
        return gear(p)
    if p.get("op") in ("union","difference") and not any(
            "conic" in e for ring in p["b"].get("profile",[]) for e in ring):
        a = build(p["a"])
        text = add_tool(a,p["b"],p["op"]=="difference")
        return Program(text,a.tool) if isinstance(a,Program) else text
    if p.get("op")=="many" and p.get("a"):
        a = build(p["a"])
        text = a
        for cutter in p["tools"]:
            text = add_tool(text,cutter,True)
        return Program(text,a.tool) if isinstance(a,Program) else text
    return source(p)


def render(req):
    text = build(req)
    check(text,getattr(text,"tool",None))
    return text
