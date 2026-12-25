"""Directed heights for box tops and rising ledges in the B18 supplement."""


def ledge(stock):
    edges, = stock["profile"]
    if len(edges)!=6:
        raise ValueError("expected a stepped section")
    w,low = edges[1]["line"][1]
    x,high = edges[3]["line"][1]
    d = stock["height"]
    path = [[0,0],[w,0],[w,low],[x,low],[x,high],[0,high],[0,0]]
    if (not 0<x<w or not 0<low<high or d<=0
            or stock["frame"]!=dict(origin=[0,0,0],x=[1,0,0],y=[0,0,1],z=[0,-1,0])
            or edges!=[{"line":path[i:i+2]} for i in range(6)]):
        raise ValueError("expected a positive step extruded towards negative Y")
    return w,d,x,low,high


def reduction(req):
    stock = req["a"]
    point, = req["points"]
    if req["action"]=="offset_faces":
        delta, = req["values"]
        if stock["kind"]=="extrude":
            w,d,x,low,high = ledge(stock)
            if point!=[(w+x)/2,-d/2,low] or low+delta<=high:
                raise ValueError("expected the low ledge to pass the high one")
            return "Raise ledge",delta
        group = "Offset top"
    elif req["action"]=="move_faces":
        delta = req["values"][-1]
        if req["values"]!=[1,0,0,0,0,1,0,0,0,0,1,delta]:
            raise ValueError("expected pure vertical translation")
        group = "Move top"
    else:
        raise ValueError("unregistered face edit")
    if stock["kind"]!="box" or stock["frame"]!=dict(
            origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]):
        raise ValueError("expected an axis-aligned box")
    w,d,h = stock["size"]
    if min(w,d,h)<=0 or point!=[w/2,d/2,h] or h+delta>=0:
        raise ValueError("expected the top to pass the bottom")
    return group,delta


def render(stock,delta=0):
    from worker import num
    if stock["kind"]=="box":
        w,d,h = stock["size"]
        return ('partdown 2\npart "Lowered top" {\n'
                f'  sketch base on xy {{ foot = rect({num(w)},{num(d)},center:[{num(w/2)},{num(d/2)}]) }}\n'
                f'  body = extrude(base,{num(h)} - {num(-delta)})\n}}\n')
    w,d,x,low,high = ledge(stock)
    level = f"{num(low)} + {num(delta)}" if delta else num(low)
    def rectangle(width):
        return f"rect({num(width)},{num(d)},center:[{num(width/2)},{num(-d/2)}])"
    return ('partdown 2\npart "Ledge" {\n'
            f'  sketch base on xy {{ foot = {rectangle(w)} }}\n'
            f'  body = extrude(base,{level})\n'
            f'  sketch rise on xy({level}) {{ land = {rectangle(x)} }}\n'
            f'  upper = extrude(rise,{num(high)} - ({level}))\n}}\n')
