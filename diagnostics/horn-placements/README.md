# Axis-contact retry with c310fa9

[UpPart #15](https://github.com/pzfreo/partup/issues/15) contains the
[original reproduction and volume derivation](issue.md). The initial
[#13 fixture](../horn/horn.part) built. Both [placed](placed.part)
and [three-quarter](three.part) controls failed. The placed control
also fails at zero translation, so movement alone does not explain it.

The separate [retry](retry.csv) used the [supplied wheel](../c310/README.md)
and the three Pinched axis IDs of [round 48](../../observed/families/coverage/round48/outcomes.csv).
Both recording and replay returned the same outcomes. Each index and
Partdown file matched the archived round 48 files byte for byte. The
two partial horns still refuse. The full horn still fails B26 and its
cause remains unassigned. These retries add no wins.

To replay only this trio from the repository root with UPPART exported
and default options, use a scratch directory for judge output.

```bash
PYTHONPATH=observed/families python3 -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
import csv
import rims

with open("diagnostics/horn-placements/retry.csv") as f:
    expected = {r["id"]: (r["outcome"], r["result"]) for r in csv.DictReader(f)}
ids = {i: g for i, g in rims.plan("round48")[0].items() if g == "Pinched axis"}
assert len(ids) == 3 and ids.keys() == expected.keys()
with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for i in ids:
        copytree(rims.HERE/"coverage/round48/cases"/i, folder/"cases"/i)
    result = rims.trial(folder, ids, "replay", "round48")
    assert {i: v[:2] for i, v in result.items()} == expected
PY
```
