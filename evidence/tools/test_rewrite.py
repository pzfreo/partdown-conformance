"""Synthetic geometry tests and independent checks of the distributed split."""

from collections import Counter
import csv
import gzip
import json
import unittest
from pathlib import Path

from rewrite import Gap, cross, frame, rewrite
from split import contact_guard, dependencies, digest, validate

ROOT = Path(__file__).resolve().parents[1]
BOX = """partdown 2
part "Test" {
  sketch plan0 on place(origin:[1,2,3],z:[0,0,1],x:[1,0,0]) { section = rect(6,4,center:[3,2]) }
  body0 = extrude(plan0,5)
  sketch plan1 on place(origin:[2,3,7],z:[0,0,1],x:[1,0,0]) { section = circle(r:1) }
  body1 = cut(plan1,from:0,depth:3,outside:true)
}
"""


class Translation(unittest.TestCase):
    def test_axial_overlap(self):
        t = rewrite(BOX)
        validate(t)
        self.assertIn("xy(7)", t)
        self.assertIn("center:[4,4]", t)
        self.assertIn("extrude(plan0,1)", t)
        self.assertIn("cut(plan1,outside:true)", t)
        self.assertNotIn("depth:", t)

    def test_perpendicular_intersection(self):
        t = rewrite(
            BOX.replace(
                "z:[0,0,1],x:[1,0,0]) { section = circle",
                "z:[0,1,0],x:[1,0,0]) { section = circle",
            )
        )
        validate(t)
        self.assertIn("cut(below:xz(-6))", t)
        self.assertIn("cut(above:xz(-3))", t)

    def test_no_pose_loss(self):
        t = rewrite(BOX.replace("z:[0,0,1]", "z:[0,0.6,0.8]"))
        validate(t)
        self.assertIn("origin:[1,2,3],z:[0,0.6,0.8],x:[1,0,0]", t)
        self.assertNotIn("outside:", t)
        self.assertEqual(t.count(" = cut("), 3)
        self.assertIn("from:-3,depth:3", t)
        _, z, x = frame("place(origin:[1,2,3],z:[0,0.6,0.8],x:[1,0,0])")
        self.assertEqual(tuple(map(float, cross(z, x))), (0, 0.8, -0.6))

    def test_unsettled_frames(self):
        for t in (
            "origin:[1,2,3],z:[0,0,1]",
            "origin:[1,2,3],z:[0,0,2],x:[1,0,0]",
            "origin:[1,2,3],z:[0,0,1],x:[0,0,1]",
            "origin:[1,2,3],z:[0,0,1],x:[0.8,0,0.6]",
        ):
            with self.assertRaises(Gap):
                frame("place(" + t + ")")

    def test_rotary_history(self):
        tilted = BOX.replace("z:[0,0,1]", "z:[0,0.6,0.8]").replace(
            "extrude(plan0,5)", "revolve(plan0,axis:y,at:0)"
        ).replace("circle(r:1)", "circle(r:1,center:[4,1])")
        for action in (
            "cut(plan1,axis:y,at:-1)",
            "cut(plan1,axis:y,at:-1,outside:true)",
            "revolve(plan1,axis:y,at:-1)",
        ):
            t = rewrite(tilted.replace("cut(plan1,from:0,depth:3,outside:true)", action))
            validate(t)
            self.assertIn(action, t)
            self.assertIn("origin:[2,3,7],z:[0,0.6,0.8],x:[1,0,0]", t)
            self.assertLess(t.index("revolve(plan0"), t.index(action))
        for options in ("axis:y,at:0,angle:90 deg", "axis:[1,1],at:0", "axis:x,at:0"):
            with self.assertRaises(Gap):
                rewrite(tilted.replace("axis:y,at:0", options))
        with self.assertRaises(AssertionError):
            validate(t.replace("axis:y,at:-1", "axis:y,at:-1,angle:90 deg"))

    def test_arc_with_closing_chord(self):
        source = BOX.replace(
            "rect(6,4,center:[3,2])",
            "path([0,-3],arc([0,3],through:[5,0]),line([0,-3]))",
        )
        t = rewrite(source.replace("extrude(plan0,5)", "revolve(plan0,axis:y,at:0)"))
        validate(t)
        self.assertIn("path([0,-3],arc([0,3],through:[5,0]))", t)
        self.assertNotIn("line(", t)

    def test_skew(self):
        with self.assertRaises(Gap):
            rewrite(BOX.replace("z:[0,0,1]", "z:[0.6,0,0.8]"))

    def test_rejection_is_retained(self):
        with self.assertRaises(Gap):
            rewrite(BOX, True)

    def test_no_unsupported_flags(self):
        with self.assertRaises(AssertionError):
            validate("  body1 = cut(plan1,from:0,depth:3,outside:true)")

    def test_tangent_meridian(self):
        with self.assertRaises(Gap):
            contact_guard("""partdown 2
part "Touch" {
  sketch plan0 on xz(0) { section = path([0,-1],arc([0,1],through:[1,0])) }
  body0 = revolve(plan0,axis:y,at:0)
  sketch plan1 on xz(0) { section = path([2,-1],arc([2,1],through:[3,0])) }
  body1 = revolve(plan1,axis:y,at:2)
}
""")

    def test_two_rims_only(self):
        source = BOX.split("  sketch plan1")[0].replace(
            "rect(6,4,center:[3,2])",
            "polygon([[0,0],[6,0],[6,4],[0,4]],corner:[1,1,1,1])",
        ) + "  finish = fillet(edges(body0.bottom + body0.top,body0.sides),1)\n}\n"
        t = rewrite(source)
        validate(t)
        self.assertIn("edges(body0.start + body0.end,body0.sides)", t)
        with self.assertRaises(AssertionError):
            validate(t.replace("start + body0.end", "start"))
        with self.assertRaises(Gap):
            rewrite(source.replace("sides),1", "sides),2.5"))

    def test_two_lobes(self):
        source = BOX.split("  sketch plan1")[0].replace(
            "rect(6,4,center:[3,2])",
            "polygon([[0,0],[2,0],[2,2],[4,2],[4,5],[2,5],[2,2],[0,2]])",
        ) + "}\n"
        t = rewrite(source)
        validate(t)
        self.assertEqual(t.count(" = extrude("), 2)
        with self.assertRaises(Gap):
            rewrite(source.replace("[4,5]", "[1,5]"))

    def test_absolute_path(self):
        path = "    r0_0 = path([0,1],line([2,1]),arc([0,1],through:[1,2]))"
        validate(path)
        with self.assertRaises(AssertionError):
            validate(path.replace("through:", "center:"))

    def test_export_reports(self):
        # Both exporters must face every original check, with identical limits.
        for folder in ("scores", "split-scores"):
            output = ROOT / folder
            summary = []
            for name in ("shared", "expanded"):
                for track in ("inferred", "observed"):
                    path = ROOT / "programs" / name / track / "manifest.json"
                    inputs = json.loads(path.read_text())["entries"]
                    with gzip.open(output / f"{name}-{track}.json.gz", "rt") as f:
                        report = json.load(f)
                    counts = Counter()
                    for original, result in zip(inputs, report["entries"], strict=True):
                        self.assertEqual(original, {k: result[k] for k in original})
                        counts[result["status"]] += 1
                    self.assertEqual(dict(counts), report["counts"])
                    summary.append(dict(
                        collection=name, track=track, total=len(inputs),
                        passed=counts["pass"], counts=dict(counts),
                    ))
            self.assertEqual(summary, json.loads((output / "summary.json").read_text()))

    def test_distribution(self):
        base = ROOT / "programs"
        with (base / "ledger.csv").open() as f:
            ledger = {(r["collection"], r["program"]): r for r in csv.DictReader(f)}
        self.assertEqual(len(ledger), 5452 + 387)
        for name, total in [("shared", 387), ("expanded", 5452)]:
            m = json.loads((base / name / "manifest.json").read_text())
            refs = {e["stem"]: e for e in m["entries"]}
            self.assertEqual(len(refs), total)
            seen = set()
            for track in ["inferred", "observed"]:
                folder = base / name / track
                inputs = json.loads((folder / "manifest.json").read_text())["entries"]
                self.assertEqual(
                    {p.stem for p in folder.glob("*.part")}, {e["stem"] for e in inputs}
                )
                with gzip.open(ROOT / "scores" / f"{name}-{track}.json.gz", "rt") as f:
                    report = json.load(f)
                for e, r in zip(inputs, report["entries"], strict=True):
                    k = e["stem"]
                    self.assertNotIn(k, seen)
                    seen.add(k)
                    self.assertEqual(e, refs[k])
                    self.assertEqual(e, {key: r[key] for key in e})
                    info = ledger[name, k]
                    self.assertEqual(info["track"], track)
                    data = (folder / (k + ".part")).read_bytes()
                    self.assertEqual(digest(data), info["output_sha256"])
                    if track == "observed":
                        validate(data.decode())
                        self.assertFalse(
                            dependencies(
                                data.decode(),
                                e.get("reject"),
                                frames_checked=True,
                            )
                        )
                    else:
                        self.assertTrue(info["reason"])
                        self.assertEqual(digest(data), info["original_sha256"])
            self.assertEqual(seen, set(refs))


if __name__ == "__main__":
    unittest.main()
