"""Single circular bends and exact circular reductions of curved sections."""
from math import cos, dist, pi, sin, sqrt, tau

from families.followup import EPS, require, sector, add_tool
from families.models import arc, round_rectangle
from families.sections import through
from solids import shifted
from translate import place
from worker import append_cut, source, rules


def reduce(p):
    if p.get("op") in ("union","intersection","difference"):
        return dict(p,a=reduce(p["a"]),b=reduce(p["b"]))
    if p.get("kind")=="loft":
        require(p["profile"] == p["top"] and p["scale"] == 1, "need equal end sections")
        return dict(kind="extrude",frame=p["frame"],profile=p["profile"],height=p["height"])
    if p.get("kind")=="through":
        return through(p)
    if p.get("kind")=="revolve" and "conic" in p["profile"][0][0]:
        loop, = p["profile"]
        require(len(loop)==3 and p["angle"]==tau)
        first,second = (e["conic"] for e in loop[:2])
        r = first["b"][0]
        require(r>0 and first["a"]==[0,-r] and first["apex"]==[r,-r] and
                second["a"]==first["b"]==[r,0] and second["b"]==[0,r] and
                second["apex"]==[r,r] and loop[2]["line"]==[[0,r],[0,-r]] and
                first["w"]==second["w"]==sqrt(0.5),
                "unequal axes need an exact elliptic meridian")
        return dict(kind="sphere",frame=p["frame"],radius=r)
    return p


def pieces(p):
    """Rotate the carried frame about its y axis through the bend centre."""
    path = p["path"]
    require(len(path) in (2,3) and "line" in path[0] and "arc" in path[1])
    loop, = p["profile"]
    length = path[0]["line"]
    R,theta = (path[1]["arc"][k] for k in ("radius","angle"))
    require(0 < theta < pi and length > 0)
    if len(loop) == 1 and "arc" in loop[0]:
        circle = loop[0]["arc"]
        require(abs(circle["sweep"]) == tau and circle["center"] == [0,0])
        r = circle["radius"]
        require(0 < r < R)
        rod = dict(kind="cylinder", radius=r)
        radial = [arc([R,0],r,0,tau)]
    else:
        xs, ys, r = round_rectangle(p)
        require(xs[0] == -xs[1] and xs[1]+r < R and r > 0)
        # Radius is R-u. Reflection preserves this centred section.
        rod = dict(kind="extrude", profile=p["profile"])
        radial = []
        for edge in loop:
            if "arc" in edge:
                a = edge["arc"]
                x,y = a["center"]
                radial.append(dict(arc=dict(a, center=[R+x,y])))
            else:
                radial.append(dict(line=[[R+x,y] for x,y in edge["line"]]))
    rods = [dict(rod,frame=p["frame"],height=length)]
    center = shifted(p,[R,0,length])["frame"]
    X,Y,Z = [center[k] for k in "xyz"]
    turn = dict(kind="revolve",angle=theta,profile=[radial],
                frame=dict(origin=center["origin"],x=[-a for a in X],y=Z,z=Y))
    if len(path)==3:
        require("line" in path[2])
        c,s = (0,1) if theta==pi/2 else (cos(theta),sin(theta))
        end = shifted(p,[R*(1-c),0,length+R*s])["frame"]
        end["x"] = [c*x-s*z for x,z in zip(X,Z)]
        end["z"] = [s*x+c*z for x,z in zip(X,Z)]
        rods.append(dict(rod,frame=end,height=path[2]["line"]))
    return turn,rods


def bend(p, other=None, op=None, reverse=False):
    turn,rods = pieces(p)
    if op=="difference" and reverse:
        text = sector(turn,other,op,True)
        for rod in rods:
            text = add_tool(text,rod,True)
        return text
    text = sector(turn)
    for rod in rods:
        text = add_tool(text,rod,False)
    if other is None:
        return text
    if op!="intersection":
        return add_tool(text,other,op=="difference")
    frame = other["frame"]
    support = place(frame["origin"],frame["z"],frame["x"])
    if other["kind"]=="box":
        w,d,h = other["size"]
        section = rules.rect(w,d,w/2,d/2)
    else:
        require(other["kind"]=="cylinder")
        h = other["height"]
        section = rules.circle(other["radius"],0,0)
    reach = 2*(1+dist(p["frame"]["origin"],frame["origin"])+
               sum(q["height"] for q in rods)+3*p["path"][1]["arc"]["radius"]+h)
    bound = rules.rect(2*reach,2*reach,0,0)
    text = append_cut(text,support,bound,reach)
    text = append_cut(text,support,bound,reach,-(h+reach))
    return append_cut(text,support,(bound,"-",section),h,-h)


def render(req):
    if req.get("kind")=="sweep":
        return bend(req)
    if req.get("op") in ("union","intersection","difference"):
        for a,b in (("a","b"),("b","a")):
            if req[a].get("kind")=="sweep":
                return bend(req[a],req[b],req["op"],a=="b")
    return source(reduce(req))
