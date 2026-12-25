"""Integrate the meridian of the engraved NIST ring and its planar cuts."""
from math import atan2, dist, pi, sin
from plate_mass import ROOT, section
from exchange.ring import profiles


def measure(path,cuts):
    volume = area = 0
    for ((x,y),mid),((X,Y),_) in zip(path,path[1:]+path[:1]):
        if mid is None:
            volume += pi*(Y-y)*(x*x+x*X+X*X)/3
            area += pi*(x+X)*dist((x,y),(X,Y))
            continue
        # Recover the centre by intersecting the two perpendicular bisectors.
        a,b = mid[0]-x,mid[1]-y
        c,d = X-x,Y-y
        u,v = (a*a+b*b)/2,(c*c+d*d)/2
        h = x+(u*d-v*b)/(a*d-b*c)
        k = y+(a*v-c*u)/(a*d-b*c)
        r = dist((h,k),(x,y))
        t = atan2(y-k,x-h)
        angle = (atan2(Y-k,X-h)-t+pi)%(2*pi)-pi
        # Integrate pi x^2 dy and 2 pi x ds on the minor arc.
        def primitive(q):
            return r*(h*h*sin(q)+h*r*(q+sin(2*q)/2)+r*r*(sin(q)-sin(q)**3/3))
        volume += pi*(primitive(t+angle)-primitive(t))
        area += 2*pi*r*abs(h*angle+r*(sin(t+angle)-sin(t)))
    for _,depth,loop in cuts:
        footprint,perimeter = section(loop)
        volume -= depth*footprint
        area += depth*perimeter
    return volume,area


if __name__=="__main__":
    file, = (ROOT/"upstream/nist/ap242").glob("*ftc_11*.stp")
    print(measure(*profiles(file.read_text())))
