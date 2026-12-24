"""Straight rounds ending at a waist, and radial runs at a kink."""
from math import atan2, cos, dist, hypot, pi, sin, sqrt

from families.contacts import append
from families.extensions import compact
from families.followup import EPS, add_tool, at, require
from families.pivot import path
from rounds import sweep
from solids import local, shifted
from translate import num, place
from worker import append_cut, rules


def waist(base,feature):
    p,other = base["a"],base["b"]
    edges, = p["profile"]
    require(base["op"]=="union" and len(edges)==10)
    for e,y in [(edges[0],-15),(edges[4],15)]:
        a = e["arc"]
        require(a["center"]==[5,y] and a["radius"]==5 and a["sweep"]==-pi/2)
    lower = other["kind"]=="box"
    r = feature["size"]
    pt, = feature["points"]
    x,y,z = local(p,pt)
    require(abs(x)+abs(z-(0 if lower else 10))<EPS and abs(y)<15 and 0<r<5)
    f = p["frame"]
    plane = place(f["origin"],[-q for q in f["y"]],f["x"])
    k = r/sqrt(2)
    if lower:
        require(other["size"]==[30,40,10] and p["height"]==10)
        # Extend the bridge down, then cut its underside back to the
        # tangent arc. Its own side cylinders stop the fill at each end.
        bridge = dict(shifted(p,[0,0,-r]),height=10+r,
                      profile=[edges[:5]+[dict(line=[[0,15],[0,-15]])]])
        notch = path([0,-r],[r,0,r-k,-r+k],[41,0],[41,-6],[0,-6])
        text = append_cut(compact(bridge),plane,notch,50,-25)
        return add_tool(text,dict(other,size=[30,40,20]),False)
    require(p["height"]==other["height"]==5 and
            dist(local(p,other["frame"]["origin"]),[0,0,5])<EPS)
    notch = path([0,10-r],[r,10,r-k,10-r+k],[r,11],[-1,11],[-1,10-r])
    text = add_tool(compact(p),other,False)
    return append_cut(text,plane,notch,50,-25)


def kink(p,feature):
    (start,first,second,end,close), = p["profile"]
    a,b = first["arc"],second["arc"]
    R,S,C = a["radius"],b["radius"],b["center"]
    h,r = p["height"],feature["size"]
    begin = a["start"]
    delta = b["start"]-begin-a["sweep"]
    beta = atan2(C[1],C[0])
    finish = b["start"]+b["sweep"]
    require(a["center"]==[0,0] and close["line"]==[C,[0,0]] and R>S>r>0 and h>r)
    require(begin<beta<finish<begin+pi and hypot(*C)+S<2*R)
    require(dist(at(C,S,b["start"]),at([0,0],R,begin+a["sweep"]))<EPS)
    through = abs(delta)<=pi/180+1e-12
    require(through or abs(abs(delta)-pi/12)<EPS)
    points = feature["points"]
    require(len(points)==1 or (through and len(points)==2))
    for pt,curve in zip(points,(a,b)):
        x,y,z = local(p,pt)
        require(abs(z-h)+abs(dist([x,y],curve["center"])-curve["radius"])<EPS)
    f = p["frame"]
    plane = place(f["origin"],f["z"],f["x"])
    radial = place(f["origin"],[-q for q in f["y"]],f["x"])
    small = shifted(p,[*C,0])
    sf = small["frame"]
    k = r/sqrt(2)
    def disk(radius):
        return path([0,0],[radius,0],[radius,h-r],[radius-r,h,radius-r+k,h-r+k],[0,h])

    def side(theta,left,origin=(0,0)):
        x,y = 5*R*cos(theta),5*R*sin(theta)
        s = 1 if left else -1
        u,v = origin
        return rules.arc([u-x,v-y],[u+x,v+y],[u-s*y,v+s*x])

    # Along the centre line the small disk protrudes. On the start
    # side use the large disk, on the far side use the small disk.
    # Inward turns meet at the inner envelope, outward at the outer.
    if delta>0:
        text = sweep(small,disk(S),True) if through else sweep(dict(small,height=h),rules.circle(S,0,0))
        text = append(text,plane,side(beta,False),"extrude({plan},"+num(h)+")")
        outside = path([R,h-r],[R-r,h,R-r+k,h-r+k],[R-r,h+1],[7*R,h+1],
                       [7*R,-1],[R,-1])
        text = append(text,radial,outside,"cut({plan},axis:y,at:0)")
    else:
        text = append_cut(sweep(p,disk(R),True),plane,side(beta,True),h+2,-h-1)
        if through:
            support = place(sf["origin"],[-q for q in sf["y"]],sf["x"])
            text = append(text,support,disk(S),"revolve({plan},axis:y,at:0)")
        else:
            text = append(text,place(sf["origin"],sf["z"],sf["x"]),rules.circle(S,0,0),
                          "extrude({plan},"+num(h)+")")
    text = append_cut(text,plane,side(begin,False),h+2,-h-1)
    outside = (side(finish,True,C),"&",side(beta,True))
    return append_cut(text,plane,outside,h+2,-h-1)


def render(req):
    if req.get("op")=="fillet":
        p,f = req["a"],req["feature"]
        return waist(p,f) if p.get("op")=="union" else kink(p,f)
    if req.get("op")=="union":
        return add_tool(compact(req["a"]),req["b"],False)
    return compact(req)
