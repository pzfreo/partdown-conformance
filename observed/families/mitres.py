"""Planar rolling contacts and mitres of independent top fillets."""
from math import dist,hypot
from families import projected, projected_edges
from families.chord import curve,finish
from families.followup import require
from translate import vec,num
from worker import source


def tangencies(stock,q,r):
    """Solve the intersection of two inward parallel curves."""
    require(stock["op"]=="intersection" and r>0)
    paths=[curve(stock[k]) for k in ("a","b")]
    initial=[locate(q) for _,locate in paths]
    require(max(e for _,e in initial)<1e-9)
    u,v=[t for t,_ in initial]

    def offset(j,t):
        f=paths[j][0]
        x,y=f(t)
        # A symmetric fourth-order derivative stencil on the C2 curve.
        h=1e-4
        dx,dy=[a-8*b+8*c-d for a,b,c,d in zip(*(f(t+i*h) for i in (-2,-1,1,2)))]
        s=r/hypot(dx,dy)
        return x-s*dy,y+s*dx

    def residual(u,v):
        return tuple(a-b for a,b in zip(offset(0,u),offset(1,v)))

    for _ in range(12):
        x,y=residual(u,v)
        if hypot(x,y)<1e-10:
            break
        h=1e-5
        a,c=[(m-n)/(2*h) for m,n in zip(residual(u+h,v),residual(u-h,v))]
        b,d=[(m-n)/(2*h) for m,n in zip(residual(u,v+h),residual(u,v-h))]
        det=a*d-b*c
        require(abs(det)>1e-8)
        u-=(d*x-b*y)/det
        v-=(a*y-c*x)/det
    require(hypot(*residual(u,v))<1e-9)
    center=offset(0,u)
    require(dist(center,q)>r)
    contacts=[f(t) for (f,_),t in zip(paths,(u,v))]
    for (_,locate),point in zip(paths,contacts):
        require(abs(dist(point,center)-r)<1e-9 and abs(locate(center)[1]-r)<1e-9)
    return center,contacts


def upright(stock,feature):
    a,b=stock["a"],stock["b"]
    require(a["frame"]==b["frame"]==dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
    h=a["height"]
    point,=feature["points"]
    require(h==b["height"] and 0<point[2]<h)
    q=point[:2]
    r=feature["size"]
    center,(l,rim)=tangencies(stock,q,r)
    # Trim through the chord, then add back the maximal inscribed disk.
    dx,dy=rim[0]-l[0],rim[1]-l[1]
    n=(-dy,dx)
    if sum((x-y)*z for x,y,z in zip(q,l,n))<0:
        l,rim=rim,l
        dx,dy=-dx,-dy
        n=(-dy,dx)
    def corner(t,s):
        return [x+t*d+s*v for x,d,v in zip(l,(dx,dy),n)]
    points=[corner(-.5,0),corner(1.5,0),corner(1.5,2),corner(-.5,2)]
    shape="polygon(["+",".join(map(vec,points))+"])"
    return finish(projected.render(stock,True),
                  f'  sketch tip on xy(0) {{ chord = {shape} }}\n'
                  f'  clip = cut(tip,from:{num(-h-1)},depth:{num(h+2)})\n'
                  f'  sketch contact on xy(0) {{ disk = circle(r:{num(r)},center:{vec(center)}) }}\n'
                  f'  roundTip = extrude(contact,{num(h)})\n')


def render(req):
    if req.get("op")!="fillet":
        return projected_edges.render(req)
    stock,f=req["a"],req["feature"]
    require(f["act"]=="fillet" and f["size"]>0)
    if stock.get("op")=="intersection":
        return upright(stock,f)
    box,lens=stock["a"],stock["b"]
    require(box["kind"]=="box" and box["size"]==[26,20,8])
    require(box["frame"]==dict(origin=[-8,-10,-8],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
    require(lens["op"]=="intersection" and stock["op"] in ("difference","union"))
    boss=stock["op"]=="union"
    halves=[]
    for key in ("a","b"):
        p=lens[key]
        _,locate=curve(p)
        pt,=[q for q in f["points"] if locate(q[:2])[1]<1e-9]
        require(pt[2]==(4 if boss else 0))
        body=projected.prism(p,True)
        if not boss:
            wide=dict(box,size=[60,60,10],frame=dict(box["frame"],origin=[-30,-30,-10]))
            body=projected.remove(source(wide),body)
        halves.append(finish(body,f'  rounding = fillet(edges(near: {vec(pt)}),{num(f["size"])})\n'))
    if boss:
        common=projected.remove(halves[0],projected.remove(projected.block(40),halves[1]))
        return projected.remove(projected.block(41),projected.remove(projected.block(42),source(box),common))
    # Union the two recessed slabs within the original block.
    return projected.remove(source(box),projected.remove(projected.block(40),*halves))
