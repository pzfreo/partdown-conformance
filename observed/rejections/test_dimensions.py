"""Negative controls for the opt-in adapter. No benchmark builds."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"suite"))
from dimensions import classify, dimension


class TestDimensions(unittest.TestCase):
    def test_only_specific_diagnostic(self):
        why = "expected positive length"
        self.assertEqual(classify({"invalid":why},why,True), {"invalid":why})
        self.assertEqual(classify({"failed":"error: input.part:"+why+"\n"},why,False),
                         {"invalid":why})
        for mode in (True,False):
            for answer in ({"invalid":"expected positive sweep depth"},
                           {"failed":"error: input.part:unrelated\n"},
                           {"failed":"error: input.part:"+why+" plus another error\n"},
                           {"crash":why},{"timeout":why},{"unsupported":why},
                           {"empty":True},{"path":"accepted.step"}):
                self.assertNotIn("invalid",classify(answer,why,mode))

    def test_valid_stock_is_never_a_rejection(self):
        self.assertEqual(dimension(dict(kind="cylinder",radius=2,height=5)),("Stock",None))
        self.assertNotIn("invalid",classify({"invalid":"expected positive length"},None,True))

    def test_rim_limit_requires_a_valid_pick_and_excess_radius(self):
        stock = dict(kind="cylinder",radius=3,height=8,
                     frame=dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
        for radius,point in [(3,[3,0,8]),(4,[0,0,8]),(4,[3,0,4])]:
            with self.assertRaises(ValueError):
                dimension(dict(op="fillet",a=stock,
                               feature=dict(act="fillet",size=radius,points=[point])))

    def test_top_translation_rejects_shear_and_wrong_point(self):
        stock = dict(kind="box",size=[4,6,8],
                     frame=dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
        m = [1,0,0,0,0,1,0,0,0,0,1,-9]
        req = dict(op="direct",action="move_faces",a=stock,points=[[2,3,8]],values=m)
        self.assertEqual(dimension(req),("Move top","expected positive sweep depth"))
        for change in (dict(points=[[2,3,0]]),dict(values=m[:-1]+[-7]),
                       dict(values=[1,1]+m[2:])):
            with self.assertRaises(ValueError):
                dimension(dict(req,**change))

    def test_round_must_miss_the_wall_end(self):
        from math import sqrt
        from rolling import WORLD
        sphere = dict(kind="sphere",frame=WORLD,radius=10)
        box = dict(kind="box",frame=dict(WORLD,origin=[2,-5,0]),size=[2,10,11])
        stock = dict(op="difference",a=sphere,b=box)
        pick = [[4,0,sqrt(84)]]
        def case(r, points):
            return dict(op="fillet",a=stock,feature=dict(act="fillet",size=r,points=points))
        self.assertEqual(dimension(case(2.5,pick))[0],"Single wall")
        for req in (case(1,pick),case(2.5,[[4,0,9]]),case(2.5,pick+pick)):
            with self.assertRaises(ValueError):
                dimension(req)

    def test_all_six_edges_and_strict_inradius(self):
        from math import pi
        from rolling import WORLD
        profile = [[dict(line=[[-4,0],[4,0]]), dict(arc=dict(center=[0,0],radius=4,start=0,sweep=pi))]]
        stock = dict(kind="extrude",frame=WORLD,height=10,profile=profile)
        picks = [[4,0,5],[-4,0,5],[0,0,0],[0,0,10],[0,4,0],[0,4,10]]
        def case(r, points):
            return dict(op="fillet",a=stock,feature=dict(act="fillet",size=r,points=points))
        self.assertEqual(dimension(case(2.1,picks))[0],"Curved prism")
        for req in (case(2,picks),case(2.1,picks[:-1]+picks[:1])):
            with self.assertRaises(ValueError):
                dimension(req)

    def test_bend_limit_and_diagnostic(self):
        from math import pi
        p = dict(kind="sweep",path=[dict(line=10),dict(arc=dict(angle=pi/2,radius=5)),dict(line=10)])
        def tube(r):
            arc = dict(center=[0,0],radius=r,start=0,sweep=2*pi)
            return dict(p,profile=[[dict(arc=arc)]])
        _, diagnostic = dimension(tube(5.005))
        self.assertEqual(diagnostic,"invalid tube solid")
        for r in (4.995,5):
            with self.assertRaises(ValueError):
                dimension(tube(r))
        self.assertNotIn("invalid",classify({"invalid":"unsupported: the region crosses itself"},None,True))

    def test_plane_checks(self):
        from math import pi
        from rolling import WORLD
        profile=[[dict(arc=dict(radius=2,center=[0,0],sweep=2*pi,start=0))]]
        loft=dict(kind="through",frame=WORLD,profiles=[profile]*3,heights=[0,3,2])
        self.assertEqual(dimension(loft)[0],"Loft order")
        stock=dict(kind="box",frame=WORLD,size=[5,6,8])
        draft=dict(op="direct",action="draft",points=[[0,3,4]],a=stock,values=[0,0,0,0,0,1,1.6])
        self.assertEqual(dimension(draft)[0],"Side draft")
        for req in (dict(loft,heights=[0,1,2]),dict(loft,frame=dict(WORLD,x=[-1,0,0])),
                    dict(draft,points=[[1,3,4]]),dict(draft,values=[0,0,0,0,0,1,1.5])):
            with self.assertRaises(ValueError):
                dimension(req)

    def test_short_pitch_and_bevel_require_excess(self):
        from math import tau
        from rolling import WORLD
        pts=[[4,0],[5,0],[5,2],[4,2],[4,0]]
        thread=dict(kind="screw",frame=WORLD,profile=[[dict(line=pts[i:i+2]) for i in range(4)]],
                    rise=1/tau,angle=2*tau)
        self.assertEqual(dimension(thread)[0],"Short pitch")
        box=dict(kind="box",frame=WORLD,size=[6,4,3])
        two=dict(op="direct",a=box,action="chamfer_two",points=[[6,4,1.5],[6,2,1.5]],values=[5,1])
        three=dict(op="direct",a=box,action="chamfer_distances",
                   points=[[3,4,3],[6,2,3],[6,4,1.5]],values=[.5,.5,5])
        self.assertEqual(dimension(two)[0],"Two contacts")
        self.assertEqual(dimension(three)[0],"Three edges")
        for req in (dict(thread,rise=3/tau),dict(thread,angle=tau),dict(two,values=[2,1]),
                    dict(two,points=[[6,4,1.5],[3,4,1.5]]),dict(three,values=[.5,.5,2])):
            with self.assertRaises(ValueError):
                dimension(req)

    def test_unregistered_dimensions(self):
        for p in (dict(kind="cylinder",radius=0,height=0),
                  dict(kind="extrude",height=1)):
            with self.assertRaises(ValueError):
                dimension(p)


    def test_joint_requires_four_faces_and_interior_pick(self):
        from rolling import WORLD
        nodes = [[0,0],[4,0],[4,4],[8,4],[8,8],[4,8],[4,4],[0,4],[0,0]]
        edges = [dict(line=nodes[i:i+2]) for i in range(8)]
        stock = dict(kind="extrude", frame=WORLD, height=4, profile=[edges])
        def request(op, xyz, size=.25):
            return dict(op=op, a=stock, feature=dict(act=op, points=[xyz], size=size))
        for op in ("chamfer","fillet"):
            point = [4.,4.,1.5]
            _, why = dimension(request(op,point))
            self.assertEqual(why, "kernel: edit: no edge at [4.0, 4.0, 1.5]")
            for q in ([0,0,1.5],[4,4,0],[4,4,4],[4,3.99,1.5]):
                with self.assertRaises(ValueError):
                    dimension(request(op,q))
            with self.assertRaises(ValueError):
                dimension(request(op,point,2))
            self.assertIn("unsupported", classify({"invalid":"kernel: edit: no edge at [0,0,1.5]"},why,True))
        edges[4]["line"][0] = [7,8]
        with self.assertRaises(ValueError):
            dimension(request("fillet",point))


if __name__ == "__main__":
    unittest.main()
