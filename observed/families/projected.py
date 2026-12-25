"""Project a separate interpolating loft onto each periodic cubic span."""
from math import atan2, cos, dist, hypot, sin, sqrt

from families.cubic import at, coefficients
from families.followup import require
from families.imported import filename
from solids import local, shifted
from translate import num, place, vec
from worker import Gap, Program, rules


def metric(poly):
    """Return a positive metric with equal transformed secant speeds."""
    def row(u,t):
        x,y=[a+b*(u+t)+c*(u*u+u*t+t*t) for a,b,c in zip(*poly[1:])]
        return x*x,2*x*y,y*y

    best=None
    for j in range(1,18):
        for k in range(j+1,19):
            u,t=j/19,k/19
            a,b,c=row(0,u),row(u,t),row(t,1)
            p=[x-y for x,y in zip(a,b)]
            q=[x-y for x,y in zip(b,c)]
            x,y,z=rules.cross(p,q)
            if x+z<0:
                x,y,z=-x,-y,-z
            h=x+z
            d=hypot(x-z,2*y)
            if h>d:
                candidate=(sqrt((h+d)/(h-d)),atan2(2*y,x-z)/2,u,t)
                if best is None or candidate<best:
                    best=candidate
    require(best is not None,"no positive projection metric on the sample grid")
    return best


def extension(ctrl,center):
    """Look in both directions for a simple continuation around the centre."""
    winner=None
    for t in (1,1.125,1.25,1.5,1.75,2,2.5,3,4,5,6,8):
        if winner and t*t>=winner[0]:
            break
        for sign in (1,-1):
            poly=coefficients(*ctrl[::sign])
            scaled=[tuple(x*t**i for x in row) for i,row in enumerate(poly)]
            a,b,c,_=scaled
            controls=[a,tuple(x+y/3 for x,y in zip(a,b)),
                      tuple(x+(2*y+z)/3 for x,y,z in zip(a,b,c)),at(scaled,1)]
            vectors=[(x-center[0],y-center[1]) for x,y in controls]
            if not all(sign*(x*v-y*u)>0 for i,(x,y) in enumerate(vectors)
                       for u,v in vectors[i+1:]):
                continue
            try:
                options=metric(scaled)
            except Gap:
                continue
            trim=at(poly,1) if t>1 else None
            candidate=scaled,controls[-1],options,sign,trim
            if t==1:
                return candidate
            cost=t*t*options[0]
            if not winner or cost<winner[0]:
                winner=cost,candidate
    if winner:
        return winner[1]
    raise Gap("no angularly ordered continuation found")


def cut_span(p,poly,end,center,radius,continued=None):
    sign,trim=1,None
    if continued:
        poly,end,options,sign,trim=extension(continued,center)
        first,last=(tuple(x-y for x,y in zip(q,center)) for q in (poly[0],end))
        cosine=sum(x*y for x,y in zip(first,last))/(hypot(*first)*hypot(*last))
        radius/=sqrt((1+cosine)/2)
    else:
        options=metric(poly)
    stretch,angle,u,v=options
    co,si=cos(angle),sin(angle)
    c=1/stretch
    s=sqrt(1-c*c)
    def lift(q):
        x,y=[a-b for a,b in zip(q,center)]
        return ((co*x+si*y)*stretch,co*y-si*x)

    knots=[0,u,v,1]
    samples=[lift(at(poly,t)) for t in knots[:-1]]+[lift(end)]
    speeds=[dist(a,b)/(v-u) for a,b,u,v in zip(samples,samples[1:],knots,knots[1:])]
    require(max(speeds)-min(speeds)<1e-9)
    def far(q):
        scale=radius/dist(q,center)
        return tuple(scale*x for x in lift(q))


    # A Bezier curve lies inside its four-control convex hull.
    a,b,d,e=poly
    controls=[a,tuple(x+y/3 for x,y in zip(a,b)),
              tuple(x+(2*y+z)/3 for x,y,z in zip(a,b,d)),end]
    if continued:
        radius=max(radius,2*max(dist(q,center) for q in controls)/sqrt((1+cosine)/2))
    outer=[far(end),far(poly[0])]
    bounds=list(map(lift,controls))+outer
    zlo=-1-max(x for x,y in bounds)*s
    zhi=p["height"]+1-min(x for x,y in bounds)*s
    # End rays bound the strip. Its far chord clears the entire blank.
    vectors=[(x-center[0],y-center[1]) for x,y in controls]
    def det(a,b):
        return a[0]*b[1]-a[1]*b[0]
    require(all(sign*det(a,b)>0 for i,a in enumerate(vectors) for b in vectors[i+1:]))
    first,last=vectors[0],vectors[-1]
    require(continued or sum(x*y for x,y in zip(first,last))>0)
    def profile(shift):
        def point(v):
            return vec([v[0]+shift,v[1]])
        return ("path("+point(samples[0])+",spline(["+",".join(map(point,samples[1:]))+
                "]),line("+point(outer[0])+"),line("+point(outer[1])+"))")
    tool=('partdown 2\npart "Spline trimming tool" {\n'
          '  sketch base on xy(0) { lower = '+profile(0)+' }\n'
          '  sketch cap on xy('+num((zhi-zlo)*c)+') { upper = '+profile((zhi-zlo)*s)+' }\n'
          '  block = loft([base,cap])\n}\n')
    if trim:
        # Keep the original sector. Its end ray and the vertical generator
        # define the plane separating the unwanted continuation.
        u,v=[x-y for x,y in zip(trim,center)]
        normal=[sign*(co*v-si*u)*c,-sign*(si*v+co*u),-sign*(co*v-si*u)*s]
        plane=place([0,0,0],normal,[s,0,c])
        reach=2*(zhi-zlo+max(hypot(*q) for q in bounds))
        tool=(tool[:-2]+f"  sketch limit on {plane} {{ mask = "+
              rules.rect(2*reach,2*reach,0,0)+" }\n"+
              "  clipped = cut(limit,depth:"+num(reach)+")\n}\n")
    f=p["frame"]
    def orient(u,v,w):
        return [u*a+v*b+w*d for a,b,d in zip(f["x"],f["y"],f["z"])]
    origin=shifted(p,[*center,zlo])["frame"]["origin"]
    basis=dict(origin=origin,x=orient(co*c,si*c,s),y=orient(-si,co,0),z=orient(-co*s,-si*s,c))
    inv=place(local(dict(frame=basis),[0,0,0]),[basis[a][2] for a in "xyz"],
              [basis[a][0] for a in "xyz"])
    return tool,inv


def prism(p,extend=False):
    require(p.get("kind")=="extrude","needs a periodic prism")
    (edge,),=p["profile"]
    spline=edge["spline"]
    ctrl=spline["ctrl"]
    n=len(ctrl)-3
    require(spline["degree"]==3 and ctrl[:3]==ctrl[-3:] and spline["knots"]==list(range(n+7)))
    center=tuple(sum(q)/n for q in zip(*ctrl[:n]))
    radius=max(dist(q,center) for q in ctrl)
    f=p["frame"]
    text=('partdown 2\npart "Cubic prism" {\n  sketch blank on '+place(f["origin"],f["z"],f["x"])+
          ' { stock = '+rules.rect(2.2*radius,2.2*radius,*center)+' }\n'
          '  body = extrude(blank,'+num(p["height"])+')\n')
    spans=[coefficients(*ctrl[i:i+4]) for i in range(n)]
    # Cyclic rays in increasing angle, with no extra winding.
    angles=[atan2(q[0][1]-center[1],q[0][0]-center[0]) for q in spans]
    require(sum(x>=y for x,y in zip(angles,angles[1:]+angles[:1]))==1)
    tools=[]
    for i,poly in enumerate(spans):
        end=spans[(i+1)%n][0]
        tool,inv=cut_span(p,poly,end,center,4*radius,ctrl[i:i+4] if extend else None)
        tools.append(tool)
        text+=f'  use side{i} = part("{filename(tool)}")\n'
        text+=f'  trim{i} = cut(import: side{i}, origin: {inv})\n'
    return Program(text+"}\n",*tools)


def remove(stock, *cutters):
    tools=[]
    if isinstance(stock,Program):
        tools=[stock.tool,*stock.additional.values()]
    text=stock[:-2]
    identity=place([0,0,0],[0,0,1],[1,0,0])
    for i,tool in enumerate(cutters):
        text+=f'  use trimTool{i} = part("{filename(tool)}")\n'
        text+=f'  difference{i} = cut(import: trimTool{i}, origin: {identity})\n'
    return Program(text+"}\n",*tools,*cutters)


def block(r):
    return ('partdown 2\npart "Enclosure" {\n  sketch plan on xy('+num(-r)+
            ') { box = '+rules.rect(2*r,2*r,0,0)+' }\n  body = extrude(plan,'+num(2*r)+')\n}\n')


def render(req,extend=False):
    if "op" not in req:
        return prism(req,extend)
    a,b=req["a"],req["b"]
    left,right=prism(a,extend),prism(b,extend)
    if req["op"]=="difference":
        return remove(left,right)
    # Bound the full prism using its original B-spline control hull.
    def bound(p):
        return (dist(p["frame"]["origin"],[0]*3)+p["height"]+
                max(hypot(*q) for q in p["profile"][0][0]["spline"]["ctrl"]))
    size=1+max(map(bound,(a,b)))
    if req["op"]=="union":
        return remove(block(size),remove(block(size+1),left,right))
    require(req["op"]=="intersection")
    return remove(left,remove(block(size),right))


def audit(record,folder):
    """Check every reachable cutter, including complements of pairs of prisms."""
    import re
    from replay import lookup
    assert lookup(folder)
    visited=set()
    def visit(name):
        if name in visited:
            return
        visited.add(name)
        text=(folder/name).read_text()
        assert text.startswith("partdown 2\n")
        imports=re.findall(r'use (\w+) = part\("([^"]+)"\)',text)
        repeated = "  copy1 = cut(import: copyTool," in text
        if repeated:
            assert record["case"].startswith("spline-prisms-")
            assert len(imports)==1 and imports[0][0]=="copyTool"
        assert text.count("cut(import:")==len(imports)+int(repeated)
        assert len(imports)==text.count("part(")
        for label,tool in imports:
            assert text.count("cut(import: "+label+", origin: place(")==1+int(repeated)
            assert tool==filename((folder/tool).read_text())
            visit(tool)
        if 'part "Roof tool"' in text or 'part "Roof chain"' in text:
            assert not imports and text.count("spline([")==4
            if 'part "Roof chain"' in text:
                assert text.count("roof = cut(loft: [base,cap])")==1
                assert text.count("trim = cut(endplan,depth:11)")==1
                assert text.count("(edges(roof,trim,convex),")==1
            else:
                assert text.count(" = loft([base,cap])")==1
        elif 'part "Spline trimming tool"' in text:
            assert not imports and text.count("spline([")==2
            assert text.count(" = loft([base,cap])")==1
            assert text.count(" = cut(limit,depth:") in (0,1)
        else:
            if 'part "Benchmark"' in text:
                from worker import validate
                if not imports:
                    validate(text)
                else:
                    if 'use cutter =' in text:
                        assert text.count(" = cut(import: cutter,")==1
                        assert text.count(" = extrude(")==1
                    else:
                        assert text.count(" = cut(import: trimTool")==1
                return
            second = record["case"].startswith("fillet-sloped-rim-") and "body1 = extrude(plan1," in text
            if second:
                assert 'part "Cubic prism"' in text
                assert "r1_2 = r1_0 & r1_1" in text
            extra = record["case"].startswith("chamfer-spline-against-spline-") and "setback = extrude(tip," in text
            tip = record["case"].startswith("fillet-spline-against-spline-") and "roundTip = extrude(contact," in text
            assert text.count(" = extrude(")==1+int(second)+int(extra)+int(tip) and imports
            if 'part "Cubic prism"' in text:
                assert text.count(" = cut(import: side")>=8
            else:
                assert 'part "Enclosure"' in text
    for step in record["steps"]:
        if step["op"]=="box":
            from worker import validate
            validate((folder/step["file"]).read_text())
            visited.add(step["file"])
            continue
        top=(folder/step["file"]).read_text()
        if step["op"]=="fillet" and "roundTip = extrude(contact," in top:
            assert record["case"].startswith("fillet-spline-against-spline-")
            assert top.count("clip = cut(tip,from:-7.0,depth:8.0)")==1
            assert top.count("disk = circle(r:1.0,center:")==1
        elif step["op"]=="fillet" and record["case"].startswith("fillet-spline-walls-at-a-sharp-corner-") and "  treatment = " not in top:
            assert sum("  rounding = fillet(edges(near: " in t.read_text() for t in folder.glob("tool-*.part"))==2
        elif step["op"] in ("chamfer","chamfer_two") and '  setback = ' in (folder/step["file"]).read_text():
            text=(folder/step["file"]).read_text()
            assert record["case"].startswith("chamfer-spline-against-spline-")
            assert text.count("chord = polygon(")==1
            assert text.count("setback = extrude(tip,6.0)")+text.count("setback = cut(tip,from:-7.0,depth:8.0)")==1
        elif step["op"]=="chamfer" and record["steps"][0]["op"]!="slab" and '  treatment = ' not in (folder/step["file"]).read_text():
            assert record["case"].startswith("chamfer-spline-walls-at-a-sharp-corner-")
            assert sum("  bevel = chamfer(edges(near: " in t.read_text() for t in folder.glob("tool-*.part"))==2
        elif step["op"] in ("fillet","chamfer"):
            text=(folder/step["file"]).read_text()
            if record["steps"][0]["op"]=="slab" and 'part "Enclosure"' in text:
                chain,=[p for p in folder.glob("tool-*.part") if 'part "Roof chain"' in p.read_text()]
                assert chain.read_text().count("  treatment = "+step["op"]+"(edges(roof,trim,convex),")==1
            else:
                assert text.count("  treatment = "+step["op"]+"(edges(near: ")==1
        else:
            assert step["op"] in ("slab","extrude","union","difference","intersection")
        visit(step["file"])
    assert visited=={p.name for p in folder.glob("*.part")}
