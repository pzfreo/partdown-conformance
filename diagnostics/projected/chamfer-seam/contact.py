"""Straight setbacks on the two connected cubic spans."""
from math import cos, sin, pi, dist

p=[(r*cos(k*pi/4),r*sin(k*pi/4)) for k,r in enumerate([4.2,4.1,4.1,4,4],1)]


def curve(k,t):
    basis=[(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
    return tuple(sum(a*b for a,b in zip(row,basis))/6 for row in zip(*p[k:k+4]))


def solve(test,end=1):
    a,b=0,end
    for _ in range(60):
        m=(a+b)/2
        if test(m):
            b=m
        else:
            a=m
    return (a+b)/2


u=solve(lambda t:curve(1,t)[0]<-2.62)
q=curve(1,u)
assert dist(q,(-2.62,2.5948137813591368))<1e-12
print(q,dist(q,curve(1,0)))
for r in (.02,.25):
    k=int(r<dist(q,curve(1,0)))
    t=solve(lambda t:dist(curve(k,t),q)<r,u if k else 1)
    a,b=(q[0],q[1]-r),curve(k,t)
    assert abs(dist(q,b)-r)<1e-12
    print(r,k,t,a,b,dist(a,b))
