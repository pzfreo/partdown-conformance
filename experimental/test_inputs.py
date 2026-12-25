"""Original controls for the supplement and its diagnostics."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from subprocess import CompletedProcess, TimeoutExpired

from generate import Gap, base, materialize
from worker import diagnostic, run, source
from judge import groups, verify
from report import verify_builds

FRAME = {"origin": [0, 0, 0], "x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}
BOX = {"kind": "box", "frame": FRAME, "size": [4, 6, 8]}
PAIR = {"op": "intersection", "a": BOX, "b": BOX}


class Requests(unittest.TestCase):
    def test_builds_cover_each_operand_once(self):
        index = [dict(id="pair", files={"a.part": "", "b.part": ""})]
        a = dict(id="pair", program="a.part", status="built", diagnostic="")
        b = dict(a, program="b.part", status="build", diagnostic="timeout")
        self.assertEqual(verify_builds(index, [a, b]), {"built": 1, "build": 1})
        for rows in (
            [a],
            [a, a],
            [a, dict(b, id="other")],
            [a, dict(b, status="built")],
        ):
            with self.assertRaises(ValueError):
                verify_builds(index, rows)

    def test_preserve_sign_and_profile_loops(self):
        self.assertIn(",-4)", base(dict(kind="sphere", frame=FRAME, radius=-4)))
        circles = [
            [dict(arc=dict(center=[x, 0], radius=1, start=0, sweep=6.283185307179586))]
            for x in (0, 5)
        ]
        text = base(dict(kind="extrude", frame=FRAME, height=3, profile=circles))
        self.assertIn("precisionSweep", text)
        self.assertIn("arc([5,0]", text)

    def test_chain_ignores_answer(self):
        case = dict(
            test="modify/example",
            input=None,
            a=BOX,
            b={"secret": 123},
            chain=[dict(act="offset", points=[], size=2), dict(exchange=True)],
            matrix=None,
            assembly=None,
            loft=None,
            feature=None,
        )
        kind, texts, _ = materialize(case)
        self.assertEqual(kind, "operation")
        text = next(iter(texts.values()))
        self.assertLess(
            text.index("directEdit(offset"), text.index("directEdit(exchange")
        )
        self.assertEqual(materialize(dict(case, b=None)), materialize(case))

    def test_grouped_tools_after_edit(self):
        stock = dict(op="direct", action="offset", a=BOX, points=[], values=[0.5])
        cutter = dict(op="union", a=BOX, b=dict(BOX, size=[2, 4, 5]))
        for op, verb in [("difference", "cut("), ("union", "extrude(")]:
            text = source(dict(op=op, a=stock, b=cutter), None)
            self.assertEqual(text.split("directEdit")[1].count(verb), 2)
        with self.assertRaisesRegex(Gap, "composite tool"):
            source(
                dict(op="difference", a=stock, b=dict(cutter, op="intersection")), None
            )

    def test_join_transformed_copy_requires_same_source(self):
        matrix = [[-1, 0, 0, 8], [0, 1, 0, 0], [0, 0, 1, 0]]
        copy = dict(op="transform", a=dict(BOX), matrix=matrix)
        join = dict(op="union", a=BOX, b=copy)
        self.assertIn("affine_join,at:[],values:[-1,0,0,8,", source(join, None))
        for other in (
            dict(join, op="difference"),
            dict(join, a=dict(BOX, size=[1, 2, 3])),
        ):
            with self.assertRaisesRegex(Gap, "edited right operand"):
                source(other, None)

    def test_named_empty_must_have_valid_prefix(self):
        req = dict(PAIR, b=dict(PAIR, op="difference"))
        with TemporaryDirectory() as tmp, patch("worker.build") as build:
            msg = {"check_prefix": True, "failed": "no material"}
            build.side_effect = [msg, {"failed": "prior failure"}]
            self.assertNotIn("empty", run(req, "test", Path(tmp), 1))
            dest = Path(tmp) / "prefix.step"
            dest.write_text("prefix")
            build.side_effect = [msg, {"path": str(dest)}]
            self.assertTrue(run(req, "test", Path(tmp), 2)["empty"])

    def test_empty_only_on_explicit_final_cut(self):
        text = 'partdown 2\npart "X" {\n  result = cut(s,depth:1)\n}\n'
        msg = "kernel: result: boolean removed all material"
        self.assertTrue(diagnostic(msg, PAIR, text)["empty"])
        self.assertIsNone(diagnostic(msg.replace("result", "prior"), PAIR, text))
        self.assertIsNone(diagnostic(msg, dict(PAIR, op="union"), text))
        self.assertIsNone(diagnostic("kernel: numerical failure", PAIR, text))

    def test_process_failure_is_never_a_rejection(self):
        signed = dict(kind="sphere", frame=FRAME, radius=-3)
        with TemporaryDirectory() as tmp, patch("live_build.subprocess.run") as proc:
            for code in (-9, 2, 101):
                proc.return_value = CompletedProcess(
                    [], code, b"", b"error: input.part:kernel: invalid result: x"
                )
                self.assertEqual(set(run(signed, "test", Path(tmp), 1)), {"failed"})
            proc.side_effect = TimeoutExpired([], 60)
            self.assertEqual(
                run(signed, "test", Path(tmp), 1), {"failed": "compiler timeout"}
            )

    def test_judge_contract(self):
        report = {
            "suite": "3.1.1",
            "contract": "3.1.1",
            "tolerance": 1e-7,
            "kernel": {"name": "partup-experimental"},
            "cases": [{"id": "a", "outcome": "fail"}],
        }
        self.assertEqual(verify(report, ["a"])[0]["outcome"], "fail")
        with self.assertRaises(ValueError):
            verify(report, ["a", "b"])
        with self.assertRaises(ValueError):
            verify(dict(report, tolerance=1e-6), ["a"])

    def test_experimental_examples_are_archived_requests(self):
        examples = Path(__file__).resolve().parent / "examples"
        for folder in ("direct", "precision", "exchange", "point-edges"):
            files = [
                path
                for path in examples.glob("*.part")
                if (INPUTS / folder / path.name).is_file()
            ]
            self.assertEqual(len(files), 1, folder)
            example = files[0]
            self.assertEqual(
                example.read_bytes(), (INPUTS / folder / example.name).read_bytes()
            )
            if folder == "exchange":
                step = example.name.split("--")[0] + ".step"
                self.assertEqual(
                    (examples / step).read_bytes(),
                    (INPUTS / folder / step).read_bytes(),
                )
        self.assertEqual(len(list(examples.glob("*.part"))), 4)

    def test_inventory(self):
        rows = json.loads((INPUTS / "index.json").read_text())
        self.assertEqual(sum(len(v) for v in groups(rows).values()), 3150)
        self.assertEqual(len(groups(rows)["rejection"]), 190)
        self.assertEqual(len(groups(rows)["nist"]), 33)
        self.assertEqual(sum(len(r["files"]) for r in rows), 5482)


if __name__ == "__main__":
    INPUTS = Path(sys.argv.pop(1))
    unittest.main()
