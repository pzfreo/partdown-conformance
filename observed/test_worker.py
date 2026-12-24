"""Independent controls for the live, observed-only adapter."""

import csv
import gzip
import json
import tarfile
from collections import Counter
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from worker import source, run, Gap
from examples import apply
from edges import joined_box, inset, tangent_rim, expand_prism
from profiles import lines, move_sides, rounded_shell, finish_holes, expand_cylinder
from report import checked, verdicts
from solids import box_walls, hollow, edit
from run import inventory
from families.models import reduce_request, expanded_cone, drilled, hollow_round

FRAME = dict(origin=[0, 0, 0], x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])
BOX = dict(kind="box", frame=FRAME, size=[10, 8, 6])
DRUM = dict(kind="cylinder", frame=FRAME, radius=5, height=4)


class Observed(unittest.TestCase):
    def test_largest_sample_is_frozen(self):
        folder = Path(__file__).parent / "families"
        with (folder / "inventory.csv").open() as f:
            rows = list(csv.DictReader(f))
        groups = dict(Counter(r["family"] for r in rows).most_common(3))
        sample = {r["id"] for r in rows if r["sample"] and r["family"] in groups}
        self.assertEqual(len(sample), 9)
        folder = folder / "largest"
        with (folder / "outcomes.csv").open() as f:
            runs = list(csv.DictReader(f))
        self.assertEqual({r["id"] for r in runs if r["group"] == "sample"}, sample)
        self.assertEqual(
            {r["id"] for r in runs if r["group"] == "remaining"},
            {
                r["id"]
                for r in rows
                if r["family"] == "Joined solid edges" and not r["sample"]
            },
        )
        ids = {r["id"] for r in runs if r["outcome"] == "pass"}
        self.assertEqual(len(ids), 13)
        with (folder / "matches.csv").open() as f:
            links = list(csv.DictReader(f))
        self.assertEqual({r["id"] for r in links if r["role"] == "edit-1"}, ids)
        with tarfile.open(folder / "inputs.tar.gz") as archive:
            for member in archive:
                self.assertEqual(
                    member.name, checked(archive.extractfile(member).read()) + ".part"
                )
            self.assertTrue(all(r["source"] in archive.getnames() for r in links))

    def test_wall_tangent_bore(self):
        from worker import tangent_hole, intersect_profile, validate

        v = [[0, 0], [8, 0], [8, 6], [0, 6]]
        border = [dict(line=[a, b]) for a, b in zip(v, v[1:] + v[:1])]
        arc = dict(center=[2, 3], radius=2, start=0, sweep=-math.tau)
        tool = dict(
            kind="extrude", frame=FRAME, height=4, profile=[border, [dict(arc=arc)]]
        )
        self.assertTrue(tangent_hole(tool))
        text = intersect_profile(BOX, tool)
        validate(text)
        self.assertEqual(text.count(" = cut("), 4)
        for x in (1.99, 2.01):
            arc["center"][0] = x
            self.assertFalse(tangent_hole(tool))

    def test_floor_edges(self):
        from families.junctions import convert

        pocket = dict(BOX, size=[6, 4, 5], frame=dict(FRAME, origin=[2, 2, 2]))
        stock = dict(op="difference", a=BOX, b=pocket)
        feature = dict(
            act="fillet", size=1, points=[[4, 2, 2], [2, 4, 2], [8, 3, 2], [4, 6, 2]]
        )
        text = source(convert(apply(stock, feature)))
        self.assertEqual(text.count(" = extrude("), 5)
        self.assertEqual(text.count(" = cut("), 1)
        with self.assertRaises(Gap):
            convert(apply(stock, dict(feature, points=feature["points"] * 2)))
        with self.assertRaises(Gap):
            convert(apply(stock, dict(feature, size=2)))

    def test_ball_seam_tangency(self):
        from families.junctions import ball_post

        ball = dict(kind="sphere", radius=6, frame=FRAME)
        post = dict(BOX, size=[2, 2, 9], frame=dict(FRAME, origin=[0, -1, 1]))
        f = dict(points=[[0, 0, 6]], size=1)
        shape = ball_post(ball, post, f)
        loop = shape["a"]["a"]["a"]["profile"][0]
        z = loop[1]["arc"]["center"]
        contact = loop[0]["line"][1]
        self.assertAlmostEqual(math.hypot(*z), 7)
        self.assertAlmostEqual(math.hypot(*contact), 6)
        self.assertAlmostEqual(math.dist(z, contact), 1)
        self.assertIn("revolve(", source(shape))
        with self.assertRaises(Gap):
            ball_post(ball, post, dict(f, points=[[0, 0, 5]]))

    def test_four_face_apex_becomes_ridge(self):
        from families.polyhedron import unit, topology

        planes = [([0, 0, -1], 0)]
        for v in ([1, 0, 1], [-1, 0, 1], [0, 2, 1], [0, -2, 1]):
            planes.append((unit(v), 10 / math.hypot(*v)))
        self.assertEqual(tuple(map(len, topology(planes))), (5, 8, 5))
        self.assertEqual(
            tuple(map(len, topology([(n, d - 1) for n, d in planes]))), (6, 9, 5)
        )

    def test_polynomial_span_probe(self):
        from families.spans import straight_spans

        curve = dict(degree=2, knots=[0, 0, 0, 1, 1, 1], ctrl=[[0, 0], [1, 1], [2, 2]])
        self.assertEqual(list(straight_spans(curve)), [True])
        self.assertEqual(
            list(straight_spans(dict(curve, ctrl=[[0, 0], [1, 1], [2, 0]]))), [False]
        )
        with self.assertRaises(ValueError):
            list(straight_spans(dict(curve, weights=[1, 1, 1])))

    def test_pilot_sample_and_holdout(self):
        folder = Path(__file__).parent / "families"
        with (folder / "inventory.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 2387)
        self.assertEqual(len(set(r["id"] for r in rows)), 2387)
        samples = {r["id"]: r["family"] for r in rows if r["sample"]}
        self.assertEqual(Counter(Counter(samples.values()).values()), {3: 38})
        reports = folder / "reports"

        def cases(name):
            with gzip.open(reports / (name + ".json.gz")) as f:
                report = json.load(f)
            self.assertEqual(report["tolerance"], 1e-7)
            self.assertEqual(report["kernel"]["tolerance"], 1e-7)
            return {c["id"]: c for c in report["cases"]}

        base = cases("models")
        negative = set((reports / "rejections.ids").read_text().splitlines())
        self.assertEqual(
            base.keys() | cases("exchange").keys() | negative, samples.keys()
        )
        strict = Counter(samples[i] for i, c in base.items() if c["result"] == "1e-7")
        holdout = cases("holdout")
        self.assertEqual(
            holdout.keys(),
            {r["id"] for r in rows if not r["sample"] and strict[r["family"]] == 3},
        )
        passed = {i for i, c in (base | holdout).items() if c["outcome"] == "pass"}
        with (reports / "matches.csv").open() as f:
            links = list(csv.DictReader(f))
        self.assertEqual(
            sorted((r["id"], r["role"]) for r in links),
            sorted((i, role) for i in passed for role in ("a", "edit-1")),
        )
        with tarfile.open(reports / "inputs.tar.gz") as archive:
            names = set()
            for member in archive:
                self.assertEqual(
                    member.name, checked(archive.extractfile(member).read()) + ".part"
                )
                names.add(member.name)
        self.assertTrue(all(r["source"] in names for r in links))

    def test_pilot_offsets(self):
        cone = dict(kind="cone", frame=FRAME, bottom=3, top=0, height=4)
        loop = expanded_cone(cone, 1)["profile"][0]
        a, b = loop[2]["line"]
        self.assertAlmostEqual(a[0], 3.8)
        self.assertAlmostEqual(b[1], 4.6)
        cutter = dict(DRUM, radius=1, height=8, frame=dict(FRAME, origin=[4, 4, -1]))
        plate = dict(op="difference", a=BOX, b=cutter)
        open_bore = drilled(plate, 0.5)
        self.assertEqual(open_bore["b"]["profile"][0][2]["line"], [[0.5, 0], [0.5, 6]])
        closed = drilled(plate, 2)
        self.assertEqual(closed["a"]["op"], "difference")
        self.assertAlmostEqual(
            closed["b"]["profile"][0][-1]["line"][1][1], 6 + math.sqrt(3)
        )
        self.assertIn("axis:y", source(closed))

    def test_pilot_rounds_and_shells(self):
        from profiles import rounded

        loop = rounded(
            [[0, 0], [10, 0], [10, 8], [0, 8]], {i: ("fillet", 1) for i in range(4)}
        )
        stock = dict(kind="extrude", frame=FRAME, height=6, profile=[loop])
        cavity = hollow_round(stock, dict(size=1.5, points=[[5, 4, 6]]))["b"]
        self.assertEqual(cavity["height"], 4.5)
        self.assertTrue(all("line" in s for s in cavity["profile"][0]))
        partial = dict(
            op="fillet", a=BOX, feature=dict(act="fillet", size=1, points=[[0, 0, 2]])
        )
        self.assertIs(reduce_request(partial), partial)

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

    def test_mirror_join_and_horizontal_round(self):
        matrix = [[-1, 0, 0, 20], [0, 1, 0, 0], [0, 0, 1, 0]]
        stock = apply(BOX, dict(mirror_join=matrix))
        self.assertEqual(joined_box(stock["a"], stock["b"])["size"], [20, 8, 6])
        finish = dict(act="fillet", size=1, points=[[15, 8, 6]])
        text = source(apply(stock, finish))
        self.assertIn("extrude(plan0,20", text)
        self.assertIn("through:", text)
        with self.assertRaises(Gap):
            source(apply(stock, dict(finish, points=[[10, 4, 6]])))
        with self.assertRaises(Gap):
            joined_box(BOX, dict(BOX, frame=dict(FRAME, origin=[10, 1, 0])))

    def test_angled_inset_and_missing_face(self):
        p = dict(
            kind="extrude",
            frame=FRAME,
            height=8,
            profile=[lines([[0, 0], [6, 0], [6, 4], [4, 6], [0, 6]])],
        )
        f = dict(
            values=[1],
            points=[
                [3, 0, 4],
                [6, 2, 4],
                [5, 5, 4],
                [2, 6, 4],
                [0, 3, 4],
                [2, 2, 0],
                [2, 2, 8],
            ],
        )
        with self.assertRaises(Gap):
            inset(p, f)
        f["values"] = [-1]
        result = inset(p, f)
        self.assertEqual(result["height"], 6)
        self.assertEqual(result["frame"]["origin"], [0, 0, 1])
        corners = [s["line"][0] for s in result["profile"][0]]
        self.assertEqual(len(corners), 5)
        self.assertAlmostEqual(max(x + y for x, y in corners), 10 - math.sqrt(2))
        with self.assertRaises(Gap):
            inset(p, dict(f, points=f["points"][:-1]))

    def test_bevel_endpoints_and_overlapping_rounds(self):
        p = dict(
            kind="extrude",
            frame=FRAME,
            height=6,
            profile=[lines([[0, 0], [10, 0], [10, 8], [0, 8]])],
        )
        first = dict(act="chamfer", size=2, points=[[0, 0, 3]])
        second = dict(act="fillet", size=0.5, points=[[2, 0, 3], [0, 2, 3]])
        self.assertIn("through:", source(apply(apply(p, first), second)))
        with self.assertRaises(Gap):
            source(apply(apply(p, first), dict(second, points=[[0, 0, 3]])))
        with self.assertRaisesRegex(Gap, "meeting corner finishes"):
            source(
                apply(
                    apply(p, dict(first, act="fillet", size=4)),
                    dict(second, size=7, points=[[10, 0, 3]]),
                )
            )

    def test_combined_never_replaces_a_translation(self):
        from combined import translate

        f = dict(act="fillet", size=1, points=[[0, 0, 2], [4, 0, 6], [6, 0, 0]])
        request = apply(BOX, f)
        with patch("combined.solids", side_effect=AssertionError):
            self.assertEqual(translate(request, lambda req: "preserved"), "preserved")
        self.assertEqual(translate(BOX, source), source(BOX))

    def test_combined_uses_a_profile_after_a_gap(self):
        from combined import translate

        p = dict(
            kind="extrude",
            frame=FRAME,
            height=5,
            profile=[lines([[0, 0], [12, 0], [0, 8]])],
        )
        req = apply(
            p, dict(act="fillet", size=1, points=[[6, 0, 5], [6, 4, 5], [0, 4, 5]])
        )
        with self.assertRaises(Gap):
            source(req)
        checked(translate(req, source).encode())

    def test_equal_sections_require_the_same_cyclic_loop(self):
        from families.sections import through

        a = lines([[0, 0], [12, 0], [0, 8]])
        p = dict(frame=FRAME, profiles=[[a], [a[1:] + a[:1]], [a]], heights=[-1, 0, 3])
        model = through(p)
        self.assertEqual(model["frame"]["origin"], [0, 0, -1])
        self.assertEqual(model["height"], 4)
        self.assertEqual(model["profile"], [a])
        for change in [dict(heights=[0, 1, 1]), dict(profiles=[[a], [a[::-1]], [a]])]:
            with self.assertRaises(Gap):
                through(dict(p, **change))

    def test_chamfer_planes_are_independent(self):
        from families.sections import unequal

        points = [[10, 8, 2], [2, 8, 6], [10, 3, 6]]
        text = unequal(BOX, points, [1, 2, 1.5])
        self.assertEqual(text.count(" = cut("), 3)
        checked(text.encode())
        for bad in [[points[0]] * 3, [[10, 8, 6], *points[1:]]]:
            with self.assertRaises(Gap):
                unequal(BOX, bad, [1, 2, 1.5])

    def test_variable_round_is_a_two_section_loft(self):
        from families.sections import variable

        low = variable(BOX, [[10, 8, 2], [10, 8, 0]], [1, 2])
        high = variable(BOX, [[10, 8, 2], [10, 8, 6]], [2, 1])
        self.assertEqual(low, high)
        self.assertTrue(low.endswith("  body0 = loft([plan0,plan1])\n}\n"))
        with self.assertRaises(Gap):
            variable(BOX, [[10, 8, 2], [0, 0, 0]], [1, 2])

    def test_mixed_l_corner(self):
        from families.rim_models import convert

        vs = [[0, 0], [10, 0], [10, 3], [4, 3], [4, 9], [0, 9]]
        p = dict(kind="extrude", frame=FRAME, height=6, profile=[lines(vs)])
        f = dict(act="fillet", size=1, points=[[4, 3, 2], [4, 5, 6], [6, 3, 6]])
        model = convert(apply(p, f))
        disk = model["b"]
        self.assertEqual(disk["frame"]["origin"], [5, 4, 0])
        self.assertEqual(disk["profile"][0][2]["arc"]["center"], [2, 5])
        checked(source(model).encode())
        for points in [
            f["points"][:2],
            f["points"] + [[4, 3, 3]],
            [[4, 3, 2], [4, 5, 0], [6, 3, 6]],
        ]:
            request = apply(p, dict(f, points=points))
            self.assertEqual(convert(request), request)

    def test_top_miters(self):
        from families.rim_models import convert

        p = dict(
            kind="extrude",
            frame=FRAME,
            height=5,
            profile=[lines([[0, 0], [12, 0], [0, 8]])],
        )
        f = dict(act="fillet", size=1, points=[[6, 0, 5], [6, 4, 5], [0, 4, 5]])
        request = apply(p, f)
        result = convert(request)
        checked(source(result).encode())
        for _ in range(3):
            self.assertEqual(result["op"], "difference")
            self.assertEqual(result["b"]["profile"][0][-1]["arc"]["radius"], 1)
            result = result["a"]
        self.assertEqual(result, p)
        duplicate = apply(p, dict(f, points=[f["points"][0]] * 3))
        self.assertEqual(convert(duplicate), duplicate)

    def test_equal_bevel_ends_on_axis(self):
        from families.rim_models import convert
        from profiles import rounded

        loop = rounded(
            [[0, 0], [12, 0], [12, 8], [0, 8]], {i: ("fillet", 2) for i in range(4)}
        )
        p = dict(kind="extrude", frame=FRAME, height=5, profile=[loop])
        for z in (0, 5):
            for r in (1, 2, 3):
                request = apply(p, dict(act="chamfer", size=r, points=[[6, 0, z]]))
                result = convert(request)
                if r > 2:
                    self.assertEqual(result, request)
                else:
                    section = result["b"]["profile"][0]
                    self.assertEqual(len(section), 4 if r == 2 else 5)
                    self.assertTrue(all("line" in segment for segment in section))
                    checked(source(result).encode())

    def test_tangent_rim(self):
        p = dict(
            kind="extrude",
            frame=FRAME,
            height=6,
            profile=[lines([[0, 0], [10, 0], [10, 8], [0, 8]])],
        )
        stock = apply(
            p,
            dict(
                act="fillet",
                size=2,
                points=[[x, y, 3] for x in (0, 10) for y in (0, 8)],
            ),
        )
        f = dict(act="fillet", size=1, points=[[5, 8, 6]])
        text = source(apply(stock, f))
        self.assertEqual(text.count(" = extrude("), 5)
        self.assertEqual(text.count(" = revolve("), 4)
        for z in (0, 6):
            limit = dict(f, size=2, points=[[5, 8, z]])
            section = tangent_rim(stock, limit)["b"]["profile"][0]
            self.assertEqual(len(section), 4)
            self.assertEqual(
                [s["arc"]["center"] for s in section if "arc" in s],
                [[0, 2 if z == 0 else 4]],
            )
            self.assertEqual(source(apply(stock, limit)).count(" = revolve("), 4)
        for pt in ([5, 4, 6], [5, 8, 2]):
            with self.assertRaises(Gap):
                tangent_rim(stock, dict(f, points=[pt]))
        with self.assertRaises(Gap):
            tangent_rim(stock, dict(f, size=2.5))

    def test_rolled_arms(self):
        vertices = [[0, 0], [10, 0], [10, 3], [4, 3], [4, 8], [0, 8]]
        p = dict(kind="extrude", frame=FRAME, height=6, profile=[lines(vertices)])
        result = expand_prism(p, 1)
        self.assertEqual(result["op"], "union")
        stock = dict(
            op="union", a=dict(BOX, size=[10, 3, 6]), b=dict(BOX, size=[4, 8, 6])
        )
        picks = [[x, y, 3] for x, y in vertices if (x, y) != (4, 3)]
        for i, (x, y) in enumerate(vertices):
            u, v = vertices[i - 1]
            picks.extend([[(x + u) / 2, (y + v) / 2, z] for z in (0, 6)])
        f = dict(act="fillet", size=1, points=picks)
        text = source(apply(stock, f))
        self.assertEqual(text.count(" = revolve("), 8)
        with self.assertRaises(Gap):
            source(apply(stock, dict(f, points=picks + [[4, 3, 2]])))
        with self.assertRaises(Gap):
            expand_prism(dict(p, profile=p["profile"] * 2), 1)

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
