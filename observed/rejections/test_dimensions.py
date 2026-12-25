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

    def test_unregistered_dimensions(self):
        for p in (dict(kind="cylinder",radius=0,height=0),
                  dict(kind="extrude",height=1)):
            with self.assertRaises(ValueError):
                dimension(p)


if __name__ == "__main__":
    unittest.main()
