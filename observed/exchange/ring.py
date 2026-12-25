"""Coaxial revolved stock with planar-bottom engraved marks."""
from math import dist, hypot

from exchange.plate import EPS, geometry, shape
from families.curved_sew import ids
from families.followup import require
from translate import num


def profiles(text):
    data,faces,axis,section,scale,vertex = geometry(text,True)
    require(scale==1)

    def edges(bound):
        loop, = ids(data[bound])
        return [ids(data[o])[0] for o in ids(data[loop])]

    def endpoints(edge):
        a,b,_ = ids(data[edge])
        return sorted([vertex(a)[:2],vertex(b)[:2]])

    rings, links, sides, floors, mouths = {}, [], [], [], []
    for bounds,s in faces:
        kind = data[s].split("(")[0]
        origin,z = axis(s)
        h = origin[2]
        if len(bounds)==1:
            b, = bounds
            if kind=="PLANE" and abs(z)>1-1e-12:
                floors.append((h,b,section(b,h)))
            else:
                require((kind=="PLANE" and abs(z)<1e-12) or
                        (kind=="CYLINDRICAL_SURFACE" and abs(z)>1-1e-12))
                sides.append((s,set(edges(b))))
            continue
        require(abs(z)>1-1e-12)
        pair = []
        for b in bounds:
            loop = edges(b)
            if len(loop)>1:
                require(kind=="PLANE")
                mouths.append((h,set(loop)))
                continue
            e, = loop
            _,_,c = ids(data[e])
            height = axis(c)[0][2]
            center,r = section(b,height)
            require(hypot(*center)<EPS)
            rings[e] = (r,height)
            pair.append(e)
        a,b = pair
        mid = None
        if kind=="PLANE":
            require(all(abs(rings[e][1]-h)<EPS for e in pair))
        else:
            require(hypot(*origin[:2])<EPS)
            r = float(data[s][:-1].split(",")[-1])
            if kind=="CYLINDRICAL_SURFACE":
                require(all(abs(rings[e][0]-r)<EPS for e in pair))
            else:
                require(kind=="TOROIDAL_SURFACE")
                major = float(data[s].split(",")[-2])
                require(all(abs(dist(rings[e],(major,h))-r)<EPS for e in pair))
                x,y = [sum(rings[e][i]-v for e in pair) for i,v in enumerate((major,h))]
                k = r/hypot(x,y)
                mid = (major+k*x,h+k*y)
        links.append((a,b,mid))

    require(len(links)==len(rings)==8 and len(mouths)==len(floors)==2)
    low = min(y for x,y in rings.values())
    base, = [l for l in links if all(abs(rings[e][1]-low)<EPS for e in l[:2])]
    links.remove(base)
    first,last = sorted(base[:2],key=rings.get,reverse=True)
    path = []
    while links:
        link, = [l for l in links if first in l[:2]]
        links.remove(link)
        a,b,mid = link
        path.append((rings[first],mid))
        first = b if first==a else a
    require(first==last)
    path.append((rings[last],None))

    # The vertical supports define the opening at the horizontal plane.
    # Some STEP trim vertices are slightly below that plane.
    cuts = []
    for floor,b,loop in floors:
        bottom = set(edges(b))
        opening = set()
        for e in bottom:
            side, = [p for p in sides if e in p[1]]
            sides.remove(side)
            s,wall = side
            upper, = wall & set.union(*(m for _,m in mouths))
            p,q = endpoints(e)
            a,b2 = endpoints(upper)
            require(len(wall)==4 and min(max(dist(p,a),dist(q,b2)),max(dist(p,b2),dist(q,a)))<EPS)
            _,_,curve = ids(data[e])
            if data[s].startswith("CYLINDRICAL_SURFACE"):
                require(data[curve].startswith("CIRCLE("))
                require(dist(axis(s)[0][:2],axis(curve)[0][:2])<EPS)
                require(abs(float(data[s][:-1].split(",")[-1])-float(data[curve][:-1].split(",")[-1]))<EPS)
            else:
                require(data[curve].startswith("LINE("))
            opening.add(upper)
        mouth, = [m for m in mouths if m[1]==opening]
        mouths.remove(mouth)
        top = mouth[0]
        require(low<floor<top and isinstance(loop,list))
        cuts.append((top,top-floor,loop))
    require(not sides)
    return path,cuts


def render(text):
    path,cuts = profiles(text)
    lines = ['partdown 2','part "Engraved ring" {',
             f'  sketch meridian on xz(0) {{ rim = {shape(path)} }}',
             '  stock = revolve(meridian,axis:y,at:0)']
    for i,(top,depth,loop) in enumerate(cuts):
        lines.append(f'  sketch mark{i} on xy({num(top)}) {{ outline{i} = {shape(loop)} }}')
        lines.append(f'  engraved{i} = cut(mark{i},depth:{num(depth)})')
    return '\n'.join([*lines,'}',''])
