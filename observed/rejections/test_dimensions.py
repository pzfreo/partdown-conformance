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

    def test_valid_inputs_are_not_probes(self):
        for p in (dict(kind="cylinder",radius=2,height=5),
                  dict(kind="cylinder",radius=0,height=0),
                  dict(kind="extrude",height=1)):
            with self.assertRaises(ValueError):
                dimension(p)


if __name__ == "__main__":
    unittest.main()
