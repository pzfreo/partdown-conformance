"""Independent integrals for cross sections of a screw motion."""
from math import asin, asinh, cos, hypot, pi, sin, sqrt

k = pi/12


def primitive(x):
    return (x*hypot(1,k*x)+asinh(k*x)/k)/2


def raised_wall(t):
    # Along the new boundary, cross its tangent with the screw velocity.
    x,y = 3+0.6*cos(t), 0.5*sin(t)
    u,v = -0.6*sin(t), 0.5*cos(t)
    return hypot(u,v,k*(x*u+y*v))


def wall_change(n):
    dt = pi/n
    mid = sum(raised_wall((i+0.5)*dt-pi/2) for i in range(n))
    ends = sum(raised_wall(i*dt-pi/2) for i in range(n))
    wall = dt*(2*mid+ends)/3  # equal endpoint values
    return wall-2*primitive(0.5)


def expected():
    delta = wall_change(4096)
    assert abs(delta-wall_change(8192)) < 1e-11
    patch = pi*0.6*0.5/2
    tool = 2*(2*primitive(1)+primitive(7)-primitive(3))
    yield "slot",24,16+3*tool
    yield "scallop",24-3*patch,16-2*patch+3*(tool+delta)
    d = asin(1/6)
    removed = sqrt(35)+36*d-6
    length = 2*(primitive(1)+primitive(sqrt(35))-primitive(3))-12*d
    for name,n,bumps in (("one",1,0),("rotor",4,0),("raised",4,4)):
        area = 36*pi-n*removed+bumps*patch
        yield name,3*area,2*area+3*(12*pi+n*length+bumps*delta)


if __name__=="__main__":
    for name,volume,area in expected():
        print(name,volume,area)
