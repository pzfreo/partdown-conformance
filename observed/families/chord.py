"""Straight setbacks on vertical spline seams, and intersected boss rims."""
from math import dist, floor
from families import projected, projected_edges
from families.cubic import coefficients, at
from families.followup import require
from translate import vec,num
from worker import Program,source


def curve(p):
    (edge,),=p["profile"]
    pts=edge["spline"]["ctrl"]
    spans=[coefficients(*pts[i:i+4]) for i in range(len(pts)-3)]
    def evaluate(t):
        return at(spans[floor(t)%len(spans)],t-floor(t))
    def locate(q):
        # Restrict the minimization to one neighbourhood on a simple loop.
        t=min((k/64 for k in range(64*len(spans))),key=lambda u:dist(evaluate(u),q))
        a,b=t-1/64,t+1/64
        for _ in range(90):
            u,v=(2*a+b)/3,(a+2*b)/3
            if dist(evaluate(u),q)<dist(evaluate(v),q):
                b=v
            else:
                a=u
        return (a+b)/2,dist(evaluate((a+b)/2),q)
    return evaluate,locate


def offsets(req):
    stock=req["a"]
    union=stock["op"]=="union"
    require(union or stock["op"]=="intersection")
    a,b=stock["a"],stock["b"]
    require(a["frame"]==b["frame"]==dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
    h=a["height"]
    require(h==b["height"])
    paths=[curve(a),curve(b)]
    if req["op"]=="direct":
        require(req["action"]=="chamfer_two")
        pick,wall=req["points"]
        require(0<wall[2]<h)
        hits=[locate(wall[:2])[1]<1e-9 for _,locate in paths]
        require(sum(hits)==1)
        sizes=req["values"] if hits[0] else req["values"][::-1]
    else:
        pick,=req["feature"]["points"]
        sizes=[req["feature"]["size"]]*2
    require(0<pick[2]<h and min(sizes)>0)
    q=pick[:2]
    def branches(path):
        f,locate=path
        t,error=locate(q)
        require(error<1e-9)
        return f,t,tuple(x-y for x,y in zip(f(t+1e-6),f(t-1e-6)))
    paths=list(map(branches,paths))
    contacts=[]
    for j,(f,t,v) in enumerate(paths):
        # Both loops are CCW. Positive cross means entering the other
        # solid. Follow the outside branch for a union and inside otherwise.
        u=paths[1-j][2]
        cross=u[0]*v[1]-u[1]*v[0]
        require(abs(cross)>1e-12)
        sign=1 if (cross>0)!=union else -1
        r=sizes[j]
        low,high=0,1/128
        while high<1 and dist(f(t+sign*high),q)<r:
            low,high=high,high+1/128
        require(high<1)
        for _ in range(55):
            mid=(low+high)/2
            if dist(f(t+sign*mid),q)<r:
                low=mid
            else:
                high=mid
        x=f(t+sign*high)
        require(abs(dist(x,q)-r)<1e-11)
        contacts.append(x)
    # Extend the chord beyond each contact. Enclose the old tip in
    # the local cutting rectangle on the same side as the witness.
    l,r=contacts
    dx,dy=r[0]-l[0],r[1]-l[1]
    length=dist(l,r)
    normal=(-dy/length,dx/length)
    depth=sum((x-y)*n for x,y,n in zip(q,l,normal))
    if depth<0:
        l,r=r,l
        dx,dy=-dx,-dy
        normal=tuple(-x for x in normal)
    require(abs(depth)>1e-4)
    def corner(t,s):
        return [x+t*d+s*n for x,d,n in zip(l,(dx,dy),normal)]
    width=abs(depth)+max(sizes)
    return [corner(-.6,0),corner(1.6,0),corner(1.6,width),corner(-.6,width)],union,h


def finish(body,extra):
    return Program(body[:-2]+extra+'}\n',body.tool,*body.additional.values())


def render(req):
    op=req.get("op")
    if op not in ("chamfer","direct"):
        return projected_edges.render(req)
    stock=req["a"]
    if stock["a"].get("kind")=="box":
        # A convex boss mitre is the intersection of the two bevelled
        # prisms, joined to the original block.
        require(stock["op"]=="union" and stock["b"]["op"]=="intersection")
        f=req["feature"]
        prisms=[]
        for key in ("a","b"):
            p=stock["b"][key]
            _,locate=curve(p)
            pt,=[q for q in f["points"] if locate(q[:2])[1]<1e-9]
            require(pt[2]==p["height"]+p["frame"]["origin"][2])
            body=projected.prism(p,True)
            prisms.append(finish(body,f'  bevel = chamfer(edges(near: {vec(pt)}),{num(f["size"])})\n'))
        lens=projected.remove(prisms[0],projected.remove(projected.block(40),prisms[1]))
        return projected.remove(projected.block(41),projected.remove(projected.block(42),source(stock["a"]),lens))
    corners,union,h=offsets(req)
    body=projected.render(stock,True)
    action='extrude(tip,'+num(h)+')' if union else 'cut(tip,from:'+num(-h-1)+',depth:'+num(h+2)+')'
    return finish(body,'  sketch tip on xy(0) { chord = polygon(['+','.join(map(vec,corners))+']) }\n'
                  '  setback = '+action+'\n')
