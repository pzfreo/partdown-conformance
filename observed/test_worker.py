"""Independent controls for the live, observed-only adapter."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from worker import source, run, Gap
from profiles import lines, move_sides, rounded_shell, finish_holes, expand_cylinder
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

    def test_subtract_drilled_stock(self):
        plate = dict(op="difference", a=BOX, b=dict(DRUM, radius=2))
        tool = dict(op="union", a=plate, b=dict(DRUM, radius=1))
        text = source(dict(op="difference", a=DRUM, b=tool))
        actions = [
            line.split(" = ")[1].split("(")[0]
            for line in text.splitlines()
            if line.startswith("  body")
        ]
        # Bounding cube minus plate, restore the bore, remove the post.
        # Clip to the original drum with two end cuts and an outside cut.
        self.assertEqual(
            actions, ["extrude", "cut", "extrude", "cut", "cut", "cut", "cut"]
        )
        self.assertIn("circle(r:2,", text)
        self.assertIn("circle(r:1,", text)
        self.assertIn("circle(r:5,", text)

    def test_intersect_assembly(self):
        tool = dict(op="union", a=BOX, b=DRUM)
        ball = dict(kind="sphere", frame=FRAME, radius=6)
        text = source(dict(op="intersection", a=ball, b=tool))
        self.assertEqual(text.count(" = extrude("), 2)
        self.assertIn("cut(plan2,axis:y,at:0,outside:true)", text)

    def test_subtract_intersection(self):
        ball = dict(kind="sphere", frame=FRAME, radius=12)
        for shape in (
            DRUM,
            ball,
            dict(kind="torus", frame=FRAME, major=6, minor=1),
            dict(kind="cone", frame=FRAME, bottom=4, top=0, height=9),
        ):
            with self.subTest(kind=shape["kind"]):
                tool = dict(op="intersection", a=BOX, b=shape)
                text = source(dict(op="difference", a=ball, b=tool))
                if shape["kind"] == "cone":
                    self.assertIn("r2_3 = r2_1 & r2_2", text)
                    self.assertIn("r2_4 = r2_0 - r2_3", text)
                else:
                    self.assertIn("r2_2 = r2_0 - r2_1", text)
                self.assertIn("body2 = revolve(plan2,axis:y,", text)
                self.assertIn("body3 = cut(plan3,axis:y,", text)
        tool = dict(op="intersection", a=DRUM, b=BOX)
        self.assertEqual(
            source(dict(op="difference", a=ball, b=tool)).count(" = extrude("), 7
        )

    def test_reject_unbounded_complement(self):
        tool = dict(op="difference", a=BOX, b=DRUM)
        with self.assertRaisesRegex(Gap, "primitive stock bound"):
            source(dict(op="difference", a=tool, b=tool))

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

    def test_close_notch_and_step(self):
        for points, pick in [
            (
                [[0, 0], [10, 0], [10, 8], [6, 8], [6, 5], [4, 5], [4, 8], [0, 8]],
                [4, 6, 1],
            ),
            ([[0, 0], [10, 0], [10, 6], [4, 6], [4, 8], [0, 8]], [7, 6, 1]),
        ]:
            stock = dict(kind="extrude", frame=FRAME, height=3, profile=[lines(points)])
            request = dict(
                op="direct", action="offset_faces", a=stock, points=[pick], values=[2]
            )
            result = move_sides(request)
            self.assertEqual(
                {tuple(s["line"][0]) for s in result["profile"][0]},
                {(0, 0), (10, 0), (10, 8), (0, 8)},
            )
            self.assertIn("rect(", source(request))
            with self.assertRaises(Gap):
                move_sides(dict(request, points=[[0, 0, 1]]))

    def test_move_bore_in_rotated_prism(self):
        frame = dict(origin=[5, 2, 0], x=[0, 1, 0], y=[-1, 0, 0], z=[0, 0, 1])
        bore = dict(arc=dict(center=[4, 4], radius=2, start=0, sweep=-math.tau))
        stock = dict(
            kind="extrude",
            frame=frame,
            height=6,
            profile=[lines([[0, 0], [10, 0], [10, 8], [0, 8]]), [bore]],
        )
        request = dict(
            op="direct",
            action="move_faces",
            a=stock,
            points=[[1, 8, 2]],
            values=[1, 0, 0, 1, 0, 1, 0, 2, 0, 0, 1, 0],
        )
        moved = move_sides(request)
        self.assertEqual(moved["b"]["frame"]["origin"], [2, 8, 0])
        self.assertEqual(moved["b"]["radius"], 2)
        self.assertIn("cut(plan1", source(request))
        with self.assertRaises(Gap):
            move_sides(dict(request, values=[1, 0.001, 0, 1, 0, 1, 0, 2, 0, 0, 1, 0]))
        changed = move_sides(dict(request, action="offset_faces", values=[0.5]))
        self.assertEqual(changed["b"]["radius"], 1.5)
        self.assertEqual(bore["arc"]["radius"], 2)

    def test_finish_both_bore_ends(self):
        drill = dict(DRUM, radius=2, height=8, frame=dict(FRAME, origin=[4, 4, -1]))
        plate = dict(op="difference", a=BOX, b=drill)
        finish = dict(act="fillet", size=1, points=[[6, 4, 0], [4, 6, 6]])
        tool = finish_holes(plate, finish)["b"]
        arcs = [seg["arc"] for seg in tool["profile"][0] if "arc" in seg]
        self.assertEqual([a["center"] for a in arcs], [[3, 1], [3, 5]])
        self.assertTrue(
            all(a["radius"] == 1 and a["sweep"] == -math.pi / 2 for a in arcs)
        )
        text = source(dict(op="fillet", a=plate, feature=finish))
        self.assertIn("cut(plan1,axis:y,at:4)", text)
        with self.assertRaises(Gap):
            finish_holes(plate, dict(finish, size=3))
        with self.assertRaises(Gap):
            finish_holes(plate, dict(finish, points=[[6, 4, 2]]))

    def test_rounded_shell_and_expansion(self):
        points = [[x, y, 3] for x in (0, 10) for y in (0, 8)]
        p = dict(op="fillet", a=BOX, feature=dict(act="fillet", points=points, size=2))
        f = dict(act="shell", points=[[4, 4, 6]], size=1)
        cavity = rounded_shell(p, f)["b"]
        self.assertEqual(cavity["height"], 5)
        self.assertEqual(
            [s["arc"]["radius"] for s in cavity["profile"][0] if "arc" in s], [1] * 4
        )
        self.assertEqual(rounded_shell(p, dict(f, size=2))["b"]["kind"], "box")
        self.assertIn("cut(plan1", source(dict(op="shell", a=p, feature=f)))
        self.assertEqual(
            [
                s["arc"]["center"]
                for s in expand_cylinder(DRUM, 1)["profile"][0]
                if "arc" in s
            ],
            [[5, 0], [5, 4]],
        )

    def test_sequential_outward_offsets(self):
        ball = dict(kind="sphere", frame=FRAME, radius=2)
        first = dict(op="direct", a=ball, action="offset", points=[], values=[1])
        self.assertEqual(
            source(dict(first, a=first, values=[2])), source(dict(ball, radius=5))
        )
        with self.assertRaises(Gap):
            source(dict(first, a=first, values=[-1]))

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
