"""Tangent three-way corner from the exterior cells of a clipped ball-centre core."""
from families.followup import add_tool, require
from solids import local, shifted
from worker import validate
from math import sqrt,dist,acos,cos,sin,pi
from families.contacts import append
from families.pivot import path
from families.envelopes import polygon
from translate import num,place,vec
from worker import rules,source,half

def add(u,v,k=1):
    return [x+k*y for x,y in zip(u,v)]

def unit(v):
    s=sqrt(sum(x*x for x in v))
    return [x/s for x in v]

def body(p,r,s,direct=False):
    w = p["size"]
    require(0<r<s<min(w))
    f = p["frame"]

    def world(v):
        return [sum(f[a][i]*t for a,t in zip("xyz",v)) for i in range(3)]

    def support(o,z,x):
        return place(shifted(p,o)["frame"]["origin"],world(z),world(x))

    if direct=="six":
        # Insetting the diagonal by r increases its sum deficit by sqrt(3)*r.
        # The inset box corner loses 3*r, so the core clip leg is s-r.
        leg=s+(2-sqrt(3))*r
        require(leg<min(w) and 2*r<min(w))
        point=shifted(p,[x-leg/3 for x in w])["frame"]["origin"]
        text=half(source(p),p,point,world([-1]*3))
        picks=[]
        for i in range(3):
            axial=w.copy()
            axial[i]=(w[i]-leg)/2
            diagonal=[x if j==i else x-leg/2 for j,x in enumerate(w)]
            for q in (axial,diagonal):
                picks.append("edges(near: "+vec(shifted(p,q)["frame"]["origin"])+")")
        return text[:-2]+"  rounds = fillet("+" + ".join(picks)+","+num(r)+")\n}\n"

    l=[x-r for x in w]
    d=s-r
    axes=[[int(i==j) for j in range(3)] for i in range(3)]
    tri=[add(l,a,-d) for a in axes]
    n=unit([1,1,1])
    core=dict(p,size=l)
    text=half(source(core),core,shifted(p,tri[0])["frame"]["origin"],world([-1]*3))
    def pad(o,z,x,region,h):
        nonlocal text
        text=append(text,support(o,z,x),region,"extrude({plan},"+num(h)+")")
    # Offset the three high faces and the new triangular face.
    for i,z in enumerate(axes):
        j,k=(i+1)%3,(i+2)%3
        u,v=l[j],l[k]
        region=polygon([0,0],[u,0],[u,v-d],[u-d,v],[0,v])
        pad([t*l[i] for t in z],z,axes[j],region,r)
    a,b,c=tri
    side=dist(a,b)
    pad(a,n,unit(add(b,a,-1)),polygon([0,0],[side,0],[side/2,side*sqrt(3)/2]),r)
    # Each square overlaps the existing strips. Its exposed quadrant
    # extends only up to the specified setback plane.
    if direct:
        require(2*r<min(w))
        picks=[]
        for i,z in enumerate(axes):
            origin=add(tri[i],z,-(w[i]-s))
            pad(origin,z,axes[(i+1)%3],rules.rect(2*r,2*r,0,0),w[i]-s)
            q=w.copy()
            q[i]=(w[i]-s)/2
            picks.append(shifted(p,q)["frame"]["origin"])
        edges=" + ".join("edges(near: "+vec(pt)+")" for pt in picks)
        text=text[:-2]+f"  rounds = fillet({edges},{num(r)})\n}}\n"
    # The three new edges still require circular sectors.
    for i,z in enumerate(axes):
        j,k=(i+1)%3,(i+2)%3
        sectors=[(tri[j],tri[k],z,acos(1/sqrt(3)))]
        if not direct:
            sectors.insert(0,(add(tri[i],z,-(w[i]-s)),tri[i],axes[j],pi/2))
        for a,b,x,angle in sectors:
            t=unit(add(b,a,-1))
            if min(rules.cross(t,x))<0:
                a,b=b,a
                t=unit(add(b,a,-1))
            region=path([0,0],[r,0],[r*cos(angle),r*sin(angle),r*cos(angle/2),r*sin(angle/2)])
            pad(a,t,x,region,dist(a,b))
    for o in tri:
        text=append(text,support(o,[0,-1,0],[1,0,0]),path([0,-r],[0,r,r,0]),"revolve({plan},axis:y,at:0)")
    return text


def render(req,direct=False):
    if req.get("op")=="difference":
        require(req["a"].get("action")=="fillet_setback" and req["b"]["kind"]=="box")
        text = add_tool(render(req["a"],direct),req["b"],True)
    elif req.get("action")=="fillet_setback":
        p = req["a"]
        require(p["kind"]=="box" and len(req["points"])==3)
        edges = set()
        for point in req["points"]:
            q = local(p,point)
            i, = [j for j,h in enumerate(p["size"]) if abs(q[j]-h)>1e-8]
            require(0<q[i]<p["size"][i])
            edges.add(i)
        require(len(edges)==3)
        text = body(p,*req["values"],direct=direct)
    else:
        text = source(req)
    if direct and req.get("op") in ("direct","difference"):
        validate_rounds(text,6 if direct=="six" else 3)
    else:
        validate(text)
    return text


def check(text,tool=None):
    assert tool is None
    validate(text)
    if "revolve(" in text:
        assert text.count(" = revolve(")==3
        assert text.count(" = extrude(")==11
        assert text.count(" = cut(") in (1,2)

def validate_rounds(text,count=3):
    """Validate the corner selector separately from the paired-rim grammar."""
    import re
    number = r"-?\d+(?:\.\d+)?(?:e[+-]?\d+)?"
    point = r"edges\(near: \[" + ",".join([number]*3) + r"\]\)"
    pattern = r"  rounds = fillet\(" + r" \+ ".join([point]*count) + ",("+number+r")\)"
    line, = [s for s in text.splitlines() if "fillet(" in s]
    match = re.fullmatch(pattern,line)
    assert match and float(match[1])>0
    validate(text.replace(line+"\n",""))
