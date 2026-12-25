"""Reduce specialized requests to ordinary constant-radius edge fillets."""
from families.extensions import selected
from families.followup import faces, require, vertical
from families.models import line
from families.sections import variable
from solids import shifted
from translate import num, vec


def intersection(p, points, radius):
    """Recover the sharp support corner behind the intervening short edge."""
    faces(p,"fillet_faces",points,[radius])  # Both tangent feet lie on the supports.
    edges, = p["profile"]
    i,j = sorted(k for loop,k in selected(p,points) if loop==0)
    if j-i==len(edges)-2:
        edges = edges[j:]+edges[:j]
        i,j = 0,2
    require(j==i+2 and all("line" in e for e in edges[i:j+1]))
    a,b = edges[i]["line"]
    c,d = edges[j]["line"]
    def delta(x,y):
        return [x[k]-y[k] for k in range(2)]
    def cross(x,y):
        return x[0]*y[1]-x[1]*y[0]
    u,v = delta(b,a),delta(d,c)
    det = cross(u,v)
    require(det>0)
    t = cross(delta(c,b),v)/det
    s = cross(u,delta(c,b))/det
    require(t>0 and s>0)
    q = [b[k]+t*u[k] for k in range(2)]
    profile = edges[:i]+[line(a,q),line(q,d)]+edges[j+1:]
    return dict(p,profile=[profile]),shifted(p,[*q,p["height"]/2])["frame"]["origin"]


def render(req,stock):
    p,op,points,radii = (req[k] for k in ("a","action","points","values"))
    if op=="fillet_faces":
        radius, = radii
        p,point = intersection(p,points,radius)
        edits = [(point,radius)]
    elif op=="fillet_variable":
        require(p["kind"]=="cylinder")
        variable(p,points,radii)  # Same radius, same closed edge, clear opposite cap.
        edits = [(points[0],radii[0])]
    else:
        require(op=="fillet_radii" and p["kind"]=="extrude")
        vertical(p,points,radii)  # Unique upright edges and positive residual sides.
        edits = list(zip(points,radii,strict=True))
    text = stock(p)[:-2]
    for j,(point,radius) in enumerate(edits):
        require(radius>0)
        text += f"  round{j} = fillet(edges(near: {vec(point)}),{num(radius)})\n"
    return text+"}\n"
