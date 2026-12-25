"""Controls for the independent four-point segments."""
from math import cos, dist, pi, sin
import unittest

from worker import Gap
from families.cubic import coefficients, samples, section


def regular():
    p = [[4*cos(i*pi/4),4*sin(i*pi/4)] for i in range(8)]
    return dict(degree=3,ctrl=p+p[:3],knots=list(range(15)))


class Cubic(unittest.TestCase):
    def test_segments(self):
        s = regular()
        self.assertEqual(section(s)[0].count("spline("),8)
        p = s["ctrl"]
        for i in range(8):
            a,b,c,d = p[i:i+4]
            poly = coefficients(a,b,c,d)
            x,y,z = samples(poly)
            # Evaluate the original uniform basis directly at the recovered parameters.
            left,middle,right = dist(poly[0],x),dist(x,y),dist(y,z)
            total = left+middle+right
            for t,q in [(left/total,x),(1-right/total,y),(1,z)]:
                weights = [(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
                expected = [sum(w*v for w,v in zip(weights,row))/6 for row in zip(a,b,c,d)]
                self.assertLess(dist(expected,q),1e-12)

    def test_irregular(self):
        s = regular()
        s["ctrl"][5][1] += .001
        self.assertRaises(Gap,section,s)

    def test_nonuniform(self):
        s = regular()
        s["knots"][6] += .25
        self.assertRaises(Gap,section,s)

    def test_open(self):
        s = regular()
        s["ctrl"][-1] = [0,0]
        self.assertRaises(Gap,section,s)


if __name__=="__main__":
    unittest.main()
