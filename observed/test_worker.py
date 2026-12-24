"""Independent controls for the live, observed-only adapter."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from worker import source, run, Gap
from report import checked, verdicts
from solids import box_walls, hollow, edit
from run import inventory

FRAME = dict(origin=[0, 0, 0], x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])
BOX = dict(kind="box", frame=FRAME, size=[10, 8, 6])
DRUM = dict(kind="cylinder", frame=FRAME, radius=5, height=4)


class Observed(unittest.TestCase):
    def test_inventory(self):
        all_ids, skipped = inventory()
        self.assertEqual(len(all_ids.keys() - skipped.keys()), 4789)
        self.assertEqual(sum(v == "STEP fixture" for v in skipped.values()), 179)

    def test_reject_foreign_report(self):
        r = dict(
            suite="3.1.1",
            contract="3.1.1",
            tolerance=1e-7,
            kernel=dict(name="partdown-observed", tolerance=1e-7),
            cases=[],
        )
        with self.assertRaisesRegex(ValueError, "incomplete"):
            verdicts(r)
        with self.assertRaisesRegex(ValueError, "tolerance"):
            verdicts(dict(r, tolerance=1e-5))

    def test_no_extension_or_inferred_call(self):
        for name in [
            "precisionSweep",
            "readStep",
            "directEdit",
            "polygon",
            "union",
            "chamfer",
            "shell",
        ]:
            with self.assertRaises(AssertionError):
                checked(
                    f'partdown 2\npart "Benchmark" {{\n  a = {name}()\n}}\n'.encode()
                )
        with self.assertRaises(AssertionError):
            checked(
                b'partdown 2\npart "Benchmark" {\n  a = fillet(edges(at:[[0,0,1]]),1)\n}\n'
            )

    def test_unsupported_never_reaches_compiler(self):
        with TemporaryDirectory() as tmp, patch("worker.build") as build:
            for request in [
                dict(op="read", text="untrusted"),
                dict(kind="slab", frame=FRAME),
            ]:
                self.assertIn("unsupported", run(request, "none", Path(tmp), 1))
            build.assert_not_called()

    def test_planes(self):
        for sign in (-1, 1):
            text = source(dict(op="half", a=BOX, origin=[0, 0, 2], normal=[0, 0, sign]))
            self.assertIn(f"z:[0.0,0.0,{sign}.0]", text)
            self.assertIn("cut(plan1,depth:", text)
        draft = source(
            dict(
                op="direct",
                action="draft",
                a=BOX,
                points=[[0, 3, 2], [10, 3, 2]],
                values=[0, 0, 0, 0, 0, 1, 0.1],
            )
        )
        self.assertEqual(draft.count(" = cut("), 2)

    def test_cavity_and_face_selection(self):
        inside = hollow(BOX, [[2, 3, 6]], 1)
        self.assertEqual(inside["size"], [8, 6, 5])
        self.assertEqual(inside["frame"]["origin"], [1, 1, 1])
        self.assertEqual(
            sum(math.prod(w["size"]) for w in box_walls(BOX, hollow(BOX, [], 1))),
            480 - 8 * 6 * 4,
        )
        with self.assertRaises(Gap):
            hollow(BOX, [[0, 0, 4]], 1)
        changed = edit(
            dict(a=DRUM, action="offset_faces", points=[[5, 0, 2]], values=[0.5])
        )
        self.assertEqual(changed["radius"], 5.5)
        self.assertEqual(changed["height"], 4)

    def test_two_rims_use_an_axial_profile(self):
        bottom = dict(
            op="fillet", a=DRUM, feature=dict(act="fillet", size=1, points=[[5, 0, 0]])
        )
        top = dict(
            op="chamfer",
            a=bottom,
            feature=dict(act="chamfer", size=0.5, points=[[0, 5, 4]]),
        )
        text = source(top)
        self.assertIn("revolve(plan0,axis:y,at:0)", text)
        self.assertNotIn("edges(", text)
        self.assertIn("through:", text)
        with self.assertRaises(Gap):
            source(dict(bottom, a=bottom))

    def test_unverified_operation_cannot_fall_back(self):
        with self.assertRaises(Gap):
            source(dict(op="direct", a=BOX, action="affine", points=[], values=[]))


if __name__ == "__main__":
    unittest.main()
