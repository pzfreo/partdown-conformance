"""Original controls for the supplement and its diagnostics."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from subprocess import CompletedProcess, TimeoutExpired

from generate import base, materialize
from worker import diagnostic, run
from judge import groups, verify

FRAME = {"origin": [0, 0, 0], "x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}
BOX = {"kind": "box", "frame": FRAME, "size": [4, 6, 8]}
PAIR = {"op": "intersection", "a": BOX, "b": BOX}


class Requests(unittest.TestCase):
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
            "kernel": {"name": "uppart-experimental"},
            "cases": [{"id": "a", "outcome": "fail"}],
        }
        self.assertEqual(verify(report, ["a"])[0]["outcome"], "fail")
        with self.assertRaises(ValueError):
            verify(report, ["a", "b"])
        with self.assertRaises(ValueError):
            verify(dict(report, tolerance=1e-6), ["a"])

    def test_inventory(self):
        rows = json.loads((INPUTS / "index.json").read_text())
        self.assertEqual(sum(len(v) for v in groups(rows).values()), 3150)
        self.assertEqual(len(groups(rows)["rejection"]), 190)
        self.assertEqual(len(groups(rows)["nist"]), 33)
        self.assertEqual(sum(len(r["files"]) for r in rows), 5482)


if __name__ == "__main__":
    INPUTS = Path(sys.argv.pop(1))
    unittest.main()
