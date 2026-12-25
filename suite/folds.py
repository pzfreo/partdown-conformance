"""B18 probes for an over-tight tube, crossing meridians and retraced arcs."""
from math import cos, hypot, pi, sin, sqrt, tau


def family(p):
    if p.get("kind")=="sweep":
        return "Bend"
    if p.get("kind") not in ("extrude","revolve") or not p.get("profile"):
        return None
    path=p["profile"][0]
    if len(path)==3 and all("arc" in e for e in path):
        return "Retrace"
    if (p["kind"]=="revolve" and len(path) in (4,5)
            and all("line" in e for e in path[:3]) and "line" not in path[3]):
        return "Dip"
    return None


def check(valid):
    if not valid:
        raise ValueError("unregistered fold")


def diagnostic(p):
    group=family(p)
    loop,=p["profile"]
    if group=="Bend":
        check(p["path"]==[dict(line=10),dict(arc=dict(angle=pi/2,radius=5)),dict(line=10)])
        edge,=loop
        a=edge["arc"]
        check(a["center"]==[0,0] and a["start"]==0 and a["sweep"]==tau and a["radius"]>5)
        return group,"invalid tube solid"
    if p["kind"]=="revolve":
        check(p["angle"]==tau)
    if group=="Retrace":
        # All three circular arcs lie on one circle. The middle reverses.
        a=loop[0]["arc"]
        angle=0
        for e,sweep in zip(loop,[.6*tau,-.2*tau,.6*tau]):
            arc=e["arc"]
            check(arc["center"]==a["center"] and arc["radius"]==a["radius"]>0)
            check(abs(arc["start"]-angle)<1e-13 and abs(arc["sweep"]-sweep)<1e-13)
            angle+=sweep
        check(a["center"][1]==0)
        return group,None
    check(group=="Dip" and p["frame"]==dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
    w,h=loop[1]["line"][1]
    corners=[[0,-h],[w,-h],[w,h],[0,h]]
    check(min(w,h)>0 and loop[:3]==[dict(line=corners[i:i+2]) for i in range(3)])
    if len(loop)==4:
        a=loop[3]["arc"]
        x,y=a["center"]
        check(y==0 and 0<x<a["radius"] and abs(hypot(x,h)-a["radius"])<1e-12)
        check(abs(a["start"]+a["sweep"]/2-pi)<1e-12 and 0<a["sweep"]<pi)
        check(abs(sin(a["start"])*a["radius"]-h)<1e-12)
    else:
        x=loop[3]["conic"]["b"][0]
        check(-w<x<0)
        for edge,a,b,c in zip(loop[3:],[[0,h],[x,0]],[[x,h],[x,-h]],[[x,0],[0,-h]]):
            check(edge["conic"]==dict(a=a,apex=b,b=c,w=sqrt(.5)))
    return group,"kernel: invalid input: revolve axis crosses the profile"


def render(p):
    from worker import place,num
    from translate import vec
    f=p['frame']
    if p['kind']=='sweep':
        a=f['origin']
        b=[t+15*u for t,u in zip(a,f['z'])]
        c=[t+15*u for t,u in zip(b,f['x'])]
        d=num(2*p['profile'][0][0]['arc']['radius'])
        feature=f'solid = tube(along:[{vec(a)},{vec(b)},{vec(c)}],d:{d},bend:5)'
    else:
        loop=p['profile'][0]
        rev=p['kind']=='revolve'
        if len(loop)==3:
            radius=loop[0]['arc']['radius']
            cx=loop[0]["arc"]["center"][0]
            frame=place(f['origin'],[-v for v in f['y']] if rev else f['z'],f['x'])
            def segment(e):
                arc=e['arc']
                def q(t):
                    a=arc['start']+t*arc['sweep']
                    return vec([cx+radius*cos(a),radius*sin(a)])
                return f'arc({q(1)},through:{q(.5)})'
            sketch='path('+vec([cx+radius,0])+','+','.join(map(segment,loop))+')'
        else:
            frame='xz(0)'
            w,h=loop[1]['line'][1]
            if 'arc' in loop[3]:
                arc=loop[3]['arc']
                x=arc['center'][0]-arc['radius']
                sketch=f'path({vec([0,h])},arc({vec([0,-h])},through:{vec([x,0])}),line({vec([w,-h])}),line({vec([w,h])}))'
            else:
                dip=-loop[3]['conic']['b'][0]
                sketch=f'rect({num(w)},{num(2*h)},center:{vec([w/2,0])})\n    disk = ellipse({num(2*dip)},{num(2*h)},center:[0,0])\n    region = base + disk'
        op='revolve(profile,axis:y,at:0)' if rev else f'extrude(profile,{num(p["height"])})'
        feature=f'sketch profile on {frame} {{\n    base = {sketch}\n  }}\n  solid = {op}'
    return 'partdown 2\npart "Fold" {\n  '+feature+'\n}\n'
