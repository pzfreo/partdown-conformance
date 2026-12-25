"""Out-of-order loft sections, excessive draft, and crossing polygons."""
from math import degrees,hypot,pi,tau
from rolling import WORLD


def applies(p):
    if p.get("kind")=="through" or p.get("action")=="draft":
        return True
    if p.get("kind")!="extrude" or len(p.get("profile",[]))!=1:
        return False
    path,=p["profile"]
    h=p["height"]
    points=[[0,0],[h,0],[0,h],[h,h],[0,0]]
    return h>0 and path==[dict(line=points[i:i+2]) for i in range(4)]


def check(valid):
    if not valid:
        raise ValueError("unregistered plane limit")


def diagnostic(p):
    if p.get("kind")=="through":
        f=p["frame"]
        x,y,z=[f[k] for k in ("x","y","z")]
        check(all(abs(hypot(*v)-1)<1e-12 for v in (x,y,z)))
        check(all(abs(x[i-2]*y[i-1]-x[i-1]*y[i-2]-z[i])<1e-12 for i in range(3)))
        levels=p["heights"]
        check(len(levels)==len(p["profiles"])>=3)
        check(sum(a>b for a,b in zip(levels,levels[1:]))==1)
        for (loop,) in p["profiles"]:
            edge,=loop
            a=edge["arc"]
            check(a["radius"]>0 and a["sweep"]==tau and a["start"]==0)
        return "Loft order","loft sections must advance monotonically"
    if p.get("action")=="draft":
        box=p["a"]
        check(box["kind"]=="box" and box["frame"]==WORLD)
        w,d,h=box["size"]
        check(min(w,d,h)>0 and p["points"]==[[0,d/2,h/2]])
        check(p["values"][:6]==[0,0,0,0,0,1] and pi/2<p["values"][6]<pi)
        return "Side draft","draft needs one linear pull below 90 degrees"
    check(applies(p) and p["frame"]==WORLD)
    return "Crossed outline",None


def render(p):
    from worker import num
    from translate import vec
    lines=['partdown 2','part "Plane limit" {']
    if p.get("kind")=="through":
        stations=[]
        for j,(height,profile) in enumerate(zip(p["heights"],p["profiles"])):
            # Test in the common right-handed frame. A rigid placement
            # preserves every signed station difference.
            plane="xy("+num(height)+")"
            arc=profile[0][0]["arc"]
            name=f"layer{j}"
            stations.append(name)
            lines.append(f'  sketch {name} on {plane} {{ disk{j} = circle(r:{num(arc["radius"])},center:{vec(arc["center"])}) }}')
        lines.append("  body = loft(["+",".join(stations)+"])")
    elif p.get("action")=="draft":
        w,d,h=p["a"]["size"]
        # Fix the low X side. Continue the other three sides beyond
        # the stock and trim at the three original planes.
        m=2*(w+d+h)
        angle=degrees(p["values"][6])
        lines.extend([
            f'  sketch bottom on xy(0) {{ base = rect({num(w+m)},{num(d+2*m)},center:{vec([(w+m)/2,d/2])}) }}',
            f'  drawn = extrude(bottom,{num(h)},draft:{num(angle)} deg)',
            f'  sketch limits on xy(0) {{ border = rect({num(w)},{num(d)},center:{vec([w/2,d/2])}) }}',
            '  stock = cut(limits,outside:true)'])
    else:
        nodes=','.join(vec(e["line"][0]) for e in p["profile"][0])
        lines.extend([f'  sketch bottom on xy(0) {{ pathshape = polygon([{nodes}]) }}',
                      f'  stock = extrude(bottom,{num(p["height"])})'])
    return '\n'.join([*lines,'}',''])
