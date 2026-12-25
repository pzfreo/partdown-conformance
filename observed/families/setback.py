"""Tangent three-way corner from the exterior cells of a clipped ball-centre core."""
from families.followup import add_tool, require
from solids import local, shifted
from worker import validate
from math import sqrt,dist,acos,cos,sin,pi
from families.contacts import append
from families.pivot import path
from families.envelopes import polygon
from translate import num,place
from worker import rules,source,half

def add(u,v,k=1):
    return [x+k*y for x,y in zip(u,v)]

def unit(v):
    s=sqrt(sum(x*x for x in v))
    return [x/s for x in v]

def body(p,r,s):
    w = p["size"]
    require(0<r<s<min(w))
    f = p["frame"]

    def world(v):
        return [sum(f[a][i]*t for a,t in zip("xyz",v)) for i in range(3)]

    def support(o,z,x):
        return place(shifted(p,o)["frame"]["origin"],world(z),world(x))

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
    # Circular sectors along original edges and the three new edges.
    for i,z in enumerate(axes):
        j,k=(i+1)%3,(i+2)%3
        for a,b,x,angle in [(add(tri[i],z,-(w[i]-s)),tri[i],axes[j],pi/2),
                            (tri[j],tri[k],z,acos(1/sqrt(3)))]:
            t=unit(add(b,a,-1))
            if min(rules.cross(t,x))<0:
                a,b=b,a
                t=unit(add(b,a,-1))
            region=path([0,0],[r,0],[r*cos(angle),r*sin(angle),r*cos(angle/2),r*sin(angle/2)])
            pad(a,t,x,region,dist(a,b))
    for o in tri:
        text=append(text,support(o,[0,-1,0],[1,0,0]),path([0,-r],[0,r,r,0]),"revolve({plan},axis:y,at:0)")
    return text


def render(req):
    if req.get("op")=="difference":
        require(req["a"].get("action")=="fillet_setback" and req["b"]["kind"]=="box")
        text = add_tool(render(req["a"]),req["b"],True)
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
        text = body(p,*req["values"])
    else:
        text = source(req)
    validate(text)
    return text


def check(text,tool=None):
    assert tool is None
    validate(text)
    if "revolve(" in text:
        assert text.count(" = revolve(")==3
        assert text.count(" = extrude(")==11
        assert text.count(" = cut(") in (1,2)
